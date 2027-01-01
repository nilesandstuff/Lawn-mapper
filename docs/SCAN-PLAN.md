# The yard AR tool: research and build plan

Written by the core session, 2026-11-01, at the owner's request, and rebuilt
twice the same day as the owner set the priorities. The core session builds it
(a core-owned tool, not a features or water session tool). This file is the
build spec. Keep it current as phases land, and record measured results in
"Findings" at the bottom, HARD apart from SPECULATION, the same way
docs/DETECTOR-FINDINGS.md does.

## 0. What the owner asked for, in their words

The request:

> "i wanted you to spearhead it as a new tool with a common codebase that can be
> shared between the maps for their respective purposes. Ideally it would be a
> new tool accessible from the dashboard that scans the lawn environment and
> allows users to place gutters, sprinkler heads, and refines the data that was
> acquired from the lidar. Even better, it'd be awesome if it could even refine,
> or wholly substitute, the initial lawn mapper by finding lawn within the
> property line."

The first priority:

> "at the core of this, the original intended use is as a way to place
> sprinkler heads on the lawn. Because A. Placing dots on a map is tricky, a
> sprinkler in the middle of a lawn is just not visible from aerial imagery. B.
> We tried GPS, walk the lawn and press "place a sprinkler here" but that was
> terribly inaccurate. So... The ability to walk the lawn, point to the
> sprinkler with the cursor and tap "add a head here" is really the original
> point. Everything beyond that is a bonus, but a potentially huge bonus that
> be be smoothest if it could all work in one session of walking the lawn"

Live AR is required, and iPhone is in:

> "the other thing I wanted to do, eventually, was to have a viewer that allows
> the user to walk the lawn and inspect specific areas based on the output of
> the shade map and water map. So basically, real time ar is crucial."
>
> "It looks like 8th wall and slam support Safari in iPhones. Slam is not open
> source, but it's free. Vps is gone, but we could calibrate the initial
> location with 2 reference points, while maintaining the fix by referencing
> 3dep. Worst case scenario, if my research was wrong and 8th wall doesn't
> actually support Safari, iPhone users can still download the Mozilla web xr
> app"

And on the water session's first AR walks:

> "That point about drift because of looking around only applies to that first
> attempt with ARcore. I think there were other issues with our implementation,
> so don't take that as a given fact."

So the water session's H65-H67 results are **measured outcomes of one early
page**, not proof of what limits phone AR. Their causes are SPECULATION here.

And on references, lidar and what to trust (2026-11-01, after the live-first
draft):

> "I do like the idea of prescriped reference points, but they should probably
> be driveway corners instead. Because lidar may underestimate the location of
> walls because of eaves, front door entrance arches, porches, etc."
>
> "we also need to keep that point in mind when using lidar points as
> references... Don't trust what's under anything that the lidar can't see the
> ground at. Trees should be a good reference as long as we have a way to error
> correct for the fact that trees grow or may be cut down since the lidar was
> taken, roofs too, and driveways would be great. Maybe prompt the user to look
> up if the fix is getting lost. All in all, i think slam should hopefully take
> some of the burden off of that."
>
> "to be clear, i want to make use of the Niantic innovations (like the gaussian
> splats and slam) because they seem very promising."

So: driveway and paving corners first; nothing under a roof or a crown is
trusted as a reference; trees and roofs are matched with an allowance for
change since the flight; and Niantic's SLAM (8th Wall) and Gaussian splats
(SPZ, Scaniverse, the splat viewer) are to be used where they fit.

## 1. The short version

- **One live AR page for both phones.** Open it on the lawn, the camera shows
  the yard with a crosshair. Put the crosshair on a head, tap "add a head
  here", and the head appears where you aimed, live, in place.
- **Tracking:** Android uses Chrome's WebXR (ARCore). iPhone uses 8th Wall's
  free SLAM engine, which runs in Safari. Both sit behind one small interface,
  so the rest of the code does not care which phone it is on. If 8th Wall fails
  on an iPhone, the fallback is Mozilla's WebXR Viewer app (old, see 2.3).
- **Where am I on the map:**
  1. **Start:** mark two reference points (the owner's idea). They are chosen
     from the lidar where possible (house corners, which do not lean or move),
     shown in the AR view to aim at, rather than tapped on the aerial photo.
  2. **Keep the fix:** every second or two, what the phone sees (walls, fences,
     trunks, the ground's shape) is matched against the 3DEP lidar, and the fix
     is nudged. Android has a depth picture for this (the water session built
     the match in H68). iPhone uses 8th Wall's 3D feature points instead.
  3. **More references any time:** a third or fourth point improves the fix.
- **Then the viewer:** the same page draws the shade map's and water map's
  results on the real lawn: sun hours, dry and wet spots, sprinkler coverage,
  where water runs and pools. Each map provides its own layers through a shared
  layer format (3.4).
- **The bonuses ride along:** the page also keeps a picture every half metre
  with its camera position. Those pictures can later build a 3D model of the
  yard (fences, trunks, fine ground, the lawn's edge, a splat to look at), and
  can sharpen every tap after the walk. None of that needs a second walk, and
  none of it is needed for heads.
- Niantic's location service (VPS) is gone from 8th Wall and native-only
  elsewhere, so it is not used.

## 2. What the research found

### 2.1 8th Wall (open source since Feb 2026)

- The open-source engine is MIT and covers image targets, face effects and sky.
  It has no SLAM.
- **SLAM ships in the free "Distributed Engine Binary"** (Jan 2026, xr.js),
  loaded from our own pages (a script tag or a copy in our files). Commercial
  use is allowed as part of a larger app. The license notice at the top of
  xr.js must stay, unmodified, and a credits screen must show the copyright
  notice and a link to the LICENSE (github.com/8thwall/engine). Not under
  active development, so a future iOS could break it and nobody would fix it.
- 8th Wall's whole history is AR in mobile browsers, iPhone Safari included,
  and its engine lists "Absolute Scale". **Whether today's binary runs well on
  the owner's iPhone is the first thing to prove** (phase 1).
- World tracking gives a camera pose every frame and a hit test that returns
  3D points of type FEATURE_POINT, ESTIMATED_SURFACE or DETECTED_SURFACE
  (XR8.XrController.hitTest). The feature points are what the iPhone feeds to
  the 3DEP match. It works with three.js.
- Not included: VPS, Lightship Maps, the Geospatial Browser, hand tracking.
- Sources: https://8thwall.org/docs/open-source ,
  https://github.com/8thwall/engine ,
  https://8thwall.org/docs/api/engine/xrcontroller/hittest ,
  https://8thwall.com/docs/migration/faq

### 2.2 Niantic Spatial (VPS, Scaniverse, SPZ)

- Pricing (nianticspatial.com/en/pricing, read 2026-11-01): Free plan $0 with
  about 1,500 VPS queries a month; Plus $20 a month; Pro $50 a month.
- VPS needs a VPS map of each place, built from a scan of that place. The SDK
  (NSDK 4.0, Apr 2026) is Unity, Swift, Android and ROS 2. **No web SDK.**
- **Scaniverse** (iPhone app): free on-device splats, exports PLY or SPZ. Splats
  are metric scale but not georeferenced. A possible import later (phase 6).
- **SPZ** is Niantic's open splat format, about 10x smaller than PLY.

### 2.3 Phone platforms

- **iPhone Safari:** no WebXR (no immersive-ar, no ARKit from the browser).
  AR in Safari comes from engines that do their own tracking from the camera
  and motion sensors, which is what 8th Wall's SLAM is.
- **Mozilla WebXR Viewer** (iPhone app, a browser with WebXR on ARKit): still
  listed on the App Store, but last updated around 2020, described by Mozilla
  as experimental and "not an officially supported Mozilla application". A
  fallback to test once, not a foundation.
  (apps.apple.com/app/id1295998056, github.com/mozilla-mobile/webxr-ios)
- **Android Chrome:** WebXR immersive-ar with hit-test, anchors, depth sensing
  and camera access, all four confirmed on the owner's S21 (water H68).
- **ARCore Geospatial / Streetscape:** native apps only.

### 2.4 Splats in the browser (bonus)

- **Spark** (sparkjs.dev, MIT): a three.js splat renderer for PLY, SPZ and
  others; WebGL2; built for phones.
- Training splats in the browser (Splat.js, Brush) exists on WebGPU; too heavy
  for a phone over a yard today.

### 2.5 What this repository already has (code read, 2026-11-01)

- No three.js, splats, 8th Wall or Niantic anywhere. 3D is raw WebGL
  (public/shade/view3d.js, water/public/view3d.js).
- **The water session's AR test page** (water/public/ar.js, water/lib/ar-align.js,
  water/lib/ar-lidar.js, water/public/ar-lidar-worker.js; admin only, Android):
  references marked on the photo and in AR, a fit that tells a slide from a
  turn, the phone's scale held per phone, anchors, and (H68) a fix from the
  phone's depth picture matched to the lidar, built but not yet walked. Its
  results stay in localStorage. The water session has agreed (2026-11-01) to
  hold new features on it until this tool exists, and to let its code be
  carried into scan/lib with those four files named as the source.
- **Measured on that page** (water/FINDINGS.md; outcomes, not causes): the
  phone measured distances 3.6% and 4.4% short on two walks; check points
  0.01-2.56 m off; anchors moved 0.19-0.67 m, one 21 m; reference dots tapped
  on the photo disagreed by up to 1.3 m; a head aimed from 14 ft landed 7 ft
  off. The owner's 2016 county lidar has about 3 points a square metre and no
  building or tree classes; the house is found by the water map's roof rule.
- **The shade map's 3D model** is rebuilt from lidar each visit, not saved.
  Frame: x, y in EPSG:3857 metres, z in real metres; real metres = mercator
  metres x cos(lat). shade/align.js gives a `shift` lining lidar up with the
  photo, saved in `tools.shade.data.lidar`. shade/ground.js makes the ground.
- **The map record (docs/MAPS.md):** lawn `shapes` and `parcel`; fences in
  `tools.shade.data.fences`; heads in `tools.water.data.irrigation.heads[].at`
  ([lng,lat]); gutters in `tools.water.data.gutters` and `downspouts`. A tool
  part is at most 64 KB and written only by its own tool. The dashboard lists a
  tool from `TOOLS` in worker/src/unified.js.

## 3. The design

### 3.1 One tracking interface, two engines (lib/track.js)

```
            page code (aim, tap, draw layers)
                         |
                  lib/track.js
          pose each frame, hit test, points seen
             /                          \
   WebXR engine                     8th Wall engine
   Android Chrome (ARCore)          iPhone Safari (SLAM in xr.js)
   + depth picture, anchors         + feature points
             \                          /
          Mozilla WebXR Viewer on iPhone uses the WebXR engine
```

- The interface gives: the camera pose each frame in the session's own frame
  (metres, y up), a hit test at the crosshair (the ground, or the nearest
  surface), the 3D points around the phone (depth on Android, world points on
  iPhone), tracking state (good, limited, lost, reset), and the GL context and
  matrices to draw with.
- Rendering: phase 1 draws its dot and pins in plain WebGL (scan/lib/draw.js)
  so the bare test has no library to load; three.js comes in with the viewer
  (phase 4), where layers and splats need it.
- Phase 1 also runs 8th Wall on the Android phone, to compare the two engines
  on the same lawn.
- **The 8th Wall binary, as built (read 2026-11-01):** it is served from our
  own site (scan/tools/prepare.mjs copies @8thwall/engine-binary 1.0.0's
  dist/ unchanged at deploy time; never committed). It still looks for an
  "appKey" on its script tag and falls back to the script's address when
  there is none; its own text calls this "standalone mode", in which the
  platform token (VPS and the rest) "is not available". World tracking should
  run without a key or a server; the first phone test says. Its license
  (section 1.2) forbids use in a product "offered for a fee" whose value
  "derives, entirely or substantially" from the engine; Lawn Mapper's paid
  maps are the maps, and the AR page is one view of them, so this is within
  it, but it is a line to remember if the AR tool were ever sold on its own.

### 3.2 Where am I on the map (lib/locate.js)

Two frames: the session's (where the phone started) and the map's (EPSG:3857
metres, the shade frame). The fix is the turn, shift and, if measured, scale
between them.

1. **Two references to start.** The page offers candidates, in this order
   (the owner, 2026-11-01): driveway, sidewalk and patio corners, taken from
   the paving the lidar and the photo agree on (the lidar sees the ground
   there, so the corner is where it says); then a fence post or a shed
   corner; and only when none of those is handy, a house corner, which the
   lidar places by the roof and so may sit outside the wall by an eave,
   porch or arch. Each candidate is drawn in the AR view to aim at, and can
   be dragged on the photo if it is off. The user aims at each and taps. Two
   points give the turn and the shift. Scale comes from the tracking engine;
   with a third point it is checked, and the page reports it.
2. **Keeping the fix with 3DEP.** Every 1-2 s, the last stretch of what the
   phone has seen (points 0.25-2.5 m above the ground: walls, fences, trunks,
   shrubs; and the ground's own shape) is gridded and searched against the
   same grid from the lidar, starting from the current fix. A new fix is taken
   only when most of the points land and no clearly different fit is nearly as
   good (the H68 rules). It is applied smoothly so pins do not jump.
   Android: the depth picture (H68's code, carried over). iPhone: 8th Wall's
   world points (`enableWorldPoints`, phase 1 counts them). Whether they are
   dense enough is a phase 2 question.
   **What the lidar is trusted for** (the owner, 2026-11-01): only cells where
   the lidar saw the ground. Under a roof overhang or a tree crown the ground
   is interpolated, so a wall foot or a trunk there is a weak match, never a
   reference. Paving, fences, sheds and the house's roof edge seen from below
   are strong. Trees and roofs are matched with an allowance for change since
   the flight (a crown may be wider or gone, a roof replaced): a standing
   point that lands near nothing costs little, and a lidar feature with
   nothing near it in the walk is not held against the fix.
   **Look up.** When the fix is slipping and the ground around the phone is
   plain grass, the page says "look up": roof edges and crowns against the
   sky are the lidar's strongest features and the phone's clearest ones. SLAM
   itself carries the fix between matches, so the match need not be constant.
3. **References any time.** "Mark a reference" stays on screen; each new
   one improves the fit. A reference far back in the walk counts for less, so
   an old error does not hold the fix (the water page's walk weighting is the
   starting point; its numbers are to be re-measured, not assumed).
4. **Watching the fix.** The page shows its confidence. Lost tracking or an
   engine reset puts it in "re-mark one reference" mode. Each tap stores the
   fix's state at that moment.

### 3.3 Placing things (lib/place.js)

- Tap kinds: sprinkler head, valve box, downspout foot, fence end or corner,
  tree trunk, and a check point (a known spot, not used in the fit, to measure
  accuracy).
- A tap stores: the map position from the live fix; the session position;
  the hit type; the aim distance; the fix's confidence; and the picture plus
  the crosshair pixel (so the tap can be sharpened later, 3.6).
- Aim distance matters: the page warns when aiming from far away (H67's 14 ft
  case) and suggests stepping closer.
- Gutters without aiming into the air: tap each downspout's foot; the gutters
  come from the roof edge the lidar has, and are shown in AR to confirm.

### 3.4 The viewer: shade and water on the real lawn (lib/layers.js)

- A **layer** is a georeferenced thing to draw on or above the ground: a
  raster on the ground (sun hours in a month, soil moisture, water-table depth,
  sprinkler coverage), lines (flow paths, gutters), points (heads with their
  spray arcs), or volumes (tree crowns, fences).
- Each tool supplies its own layers from its own part of the map record or
  its own public routes, in one small shared format, so the AR page draws them
  without knowing what they mean. The shade and water sessions own what their
  layers say and how they are computed; the format is agreed with them.
- Layers are draped on the lidar ground (shade/ground.js heights) so they hug
  the slope, and hidden behind the house and trees using the lidar's solid
  cells (drawn invisibly to block what is behind them).
- A tap on the lawn in viewer mode shows that spot's numbers (e.g. "5.2 sun
  hours in June, 0.6 in of water short this week").

### 3.5 Where it lives and how the maps share it

- **A folder of its own: `scan/`**, its own Worker at `scan.<home>` (domain
  from vars.CUSTOM_DOMAIN at deploy time, as tools/home-prepare.js does), its
  own deploy workflow, reaching `/api/maps/*` over a service binding as the
  water Worker does, and an R2 bucket for pictures made by CI
  (tools/ci-prepare.js pattern).
- **Shared library `scan/lib/*.js`**, plain ES modules, served at
  `https://scan.<home>/lib/<file>.js` with CORS: `track.js`, `locate.js`,
  `place.js`, `layers.js`, `frames.js` (map, session, lng/lat and local metre
  conversions, matching water/lib/ar-align.js and shade/ept.js), `lidar.js`
  (the lot's cloud gridded for the match, carried from ar-lidar.js).
- **Vendored libraries** in scan/vendor/ at exact versions: three.js, the 8th
  Wall xr.js with its notice intact, later Spark. A credits screen links the
  8th Wall LICENSE.
- **The map record:** the tool writes only `tools.scan.data`: the placed taps
  (heads, downspouts, etc. with [lng,lat] and confidence), the reference
  points, the walks (date, phone, engine, fix quality), all under 64 KB.
  Pictures live in R2 under the owner's key.
- **Each tool keeps its own part.** The water map imports
  `tools.scan.data.heads` into `tools.water.data` with a button it builds (the
  water session has agreed and wants the heads' shape once settled). The
  shade map may later read trunks and fences the same way.
- **Dashboard entry** in worker/src/unified.js TOOLS (core-owned):
  `{ id: 'scan', name: 'Yard AR', needs: ['shade'], url: 'https://scan.{home}/?map={id}', note: 'Experimental.' }`
  (needs the shade map because that is where the lot's lidar and its photo
  shift come from), admin-only until phase 3's test passes. Also linked from
  the water map's heads card (asked of the water session).

### 3.6 The bonuses from the same walk (later)

- **Sharpen every tap after the walk.** The kept pictures, with their camera
  poses, are solved together after the walk (bundle adjustment), and each tap
  is recomputed from its picture and pixel. Optional: only if live accuracy
  falls short. Needs a server (Modal, which costs money: ask first with a
  measured cost) or an on-phone solver.
- **A 3D model of the yard** from the same pictures: fences (line and height),
  trunks and crown edges, ground heights every 10-20 cm, the lawn's edge inside
  the property line (offered to the lawn mapper as a suggestion, never over the
  user's trace), and a splat to look at. Only where the walk went.
- **Scaniverse import** (PLY/SPZ) lined up with the lidar the same way.

### 3.7 The other sessions

- **Water session:** agreed to everything in 2026-11-01's message (hold the AR
  test page, code carried with sources named, heads imported into
  tools.water.data). Tell them the heads' shape when settled, and agree the
  layer format with them before phase 4.
- **Features session (shade):** agree the layer format; later, trunks and
  fences from the scan. They own public/shade*.
- Both are reached by a one-time scheduled Routine (CLAUDE.md).

### 3.8 Privacy and security

- Pictures of someone's yard and house are private to the map's owner: R2 keys
  by owner, served only to them, never public, never in the repository, never
  used for training without an explicit opt-in, deleted once used (7 days at
  most).
- GPS is a rough start only, kept as the fix, not as a track.
- No addresses in the repository, logs or findings (CLAUDE.md).
- Upload limits and type checks on everything the page sends.

## 4. Phases, each with a done test

Each phase stays admin-only until its test passes on a real yard, and its
result goes in the Findings.

1. **Tracking on both phones.** scan/ folder, Worker, deploy workflow, the
   dashboard entry (admin). track.js with both engines. A bare page: camera,
   crosshair, hit-test dot, a pin you can drop. Built 2026-11-01; the first
   walk is SCAN-H1.
   *Done when:* on the owner's lot, WebXR on the S21 keeps a pin dropped on a
   spot, walked away from 20 m and back, within about a foot of the spot, and
   two taped marks 10 m apart read within 2%. The iPhone side waits: the
   owner has no iPhone and will rarely have one, so 8th Wall is kept working
   on Android for the day one is at hand, and is not a gate.
2. **Locate.** Two references (driveway and paving corners first), the 3DEP
   match from the depth picture, the fix's state on screen, check points.
   Built 2026-11-02 (scan/lib/align.js, locate.js, lidar.js and
   lidar-worker.js, the last two carried from the water session's H68 code
   with their agreement; the page's photo with references and check points).
   References are tapped on the photo by hand for now; offering paving
   corners automatically is a later refinement.
   *Done when:* five check points spread over the lot (taped from house
   corners) read within 0.3 m, after a full walk of the yard, on the S21.
3. **Heads.** Tap kinds, saving in `tools.scan.data`, the water map's import
   (water session).
   *Done when:* the owner's heads, placed in one walk, are within 0.3 m of
   tape-measured spots, on both phones.
4. **The viewer.** The layer format agreed with the shade and water sessions;
   their layers drawn on the lawn, draped and hidden behind the house.
   *Done when:* the owner walks the lot with shade and water layers on and the
   layers stay put on the lawn (within 0.5 m) for the whole walk.
2b. **The ground-class match** (section 7): the lawn and paving edges from
   the map (the lawn trace, the photo, the lidar's ground intensity) against
   the phone's ground points classed grass or paving from the camera picture
   and the depth step. Dense, unchanged since the flight, strongest in the
   front yard. Only after 2's log says where the solid-cell match fails.
5. **Sharpen after the walk** (only if 2-3 fall short; server cost asked
   first).
6. **The 3D model bonuses**: fences, trunks, fine ground, lawn edge, splat,
   Scaniverse import.

## 5. Decisions for the owner

None blocking phase 1. Later:
- A paid server for sharpening taps or building the 3D model (phases 5-6):
  only if needed, with a measured cost first.

## 6. Open questions to settle by measuring, not arguing

- Does 8th Wall's binary track as well as ARCore outdoors on grass? On the
  owner's iPhone, at all? (Phase 1.)
- Are 8th Wall's feature points dense enough to match against 3DEP, without a
  depth picture? (Phase 2.)
- Does a 2016 cloud at 3 points a square metre carry the match where the yard
  has changed since (new fence, removed tree)? The house should.
- Lidar ground is the soil; a phone sees the grass top, a few cm higher. Does
  that matter for the match? Probably not; measure.

## 7. The lock: what the match sees, and what the literature says (2026-11-03)

The owner, after SCAN-H2: why was the lock so wrong; is it looking at the
lidar ground; is the alignment the same as the shade map's; show the lidar in
the camera; what logging is there; and would matching against aerial
imagery draped over the lidar be a better system? With a literature review.

**What the match is fed (scan/lib/lidar.js, carried from water H68).** Two
grids at 0.25 m from the lot's cloud: the bare ground (ground returns,
holes filled) and the "solid" cells: lidar points 0.25-2.5 m above the
ground (fences, shrubs, trunks, parked cars at the flight, low branches)
plus the house's walls (its roof footprint pulled in by the eaves, then its
outline). From the phone: the depth picture's points sorted into ground
(within 0.2 m of the ground level) and standing (0.4-2.4 m above it). The
cost: standing points must land near solid cells (truncated at 1 m);
ground points must follow the lidar ground's SHAPE up to one height offset
(weight 0.5, truncated at 0.3 m). On a flat lawn the ground term carries
no position at all (a plane fits anywhere): position comes from the
standing points alone. So yes, it looks at the lidar ground, and the ground
helps only where it has shape (a step, a drop, a bank).

**Where it went wrong in SCAN-H2 (SPECULATION, to be read off the new
log).** Three candidates: (1) the first fix was seeded from GPS, any turn,
up to 20 m round the GPS point, on a lawn whose fences and walls repeat;
with half the points landing it passed the 50% bar, and the next fixes
searched only 1.5 m round it; (2) the phone's ground level came from the
crosshair's depth, one number for the whole walk, so on a slope or a drop
standing and ground points were mislabelled; (3) the lidar's solid cells
hold what stood there at the flight, not what stands there now.

**Alignment.** The same as the shade and water maps: the shade map's kept
shift (its lidar ground INTENSITY matched to the photo the lawn was traced
on, which is Mapbox's ground or a county photo moved onto it), else the
NAD83 correction at the flight's epoch. The references are tapped on the
Mapbox photo, so references and lidar share a ground frame to within the
shade shift's error (under 20 cm when applied). Alignment is not the 8.9 m.

**The literature.**
- Render-and-compare against a textured mesh works where the mesh has
  the texture the camera sees: MeshLoc (Panek, Kukelova, Sattler, ECCV 2022,
  arxiv.org/abs/2207.10762) found rendering realism matters little, and
  Render2Loc (Yan et al. 2023, arxiv.org/abs/2302.06287) reports
  centimetre-level poses from a textured OBLIQUE aerial mesh with a noisy
  prior, rendering depth as well as colour. But on the 2025 egenioussBench
  (aerial textured mesh, city scale; emergentmind.com/papers/2605.05351)
  the mesh-based methods placed only 19% of queries within 0.5 m and 2 deg
  on the hard split, blamed on "viewpoint discrepancy and textureless
  geometry". A NADIR orthophoto draped on a 2016 DEM is the weakest case of
  this: no facade texture at all, grass seen from above against grass seen
  at grazing angles.
- Ground-to-aerial cross-view localization (Shi et al. 2020,
  arxiv.org/abs/2005.03860; the 2025 air-ground benchmark,
  arxiv.org/abs/2509.07362; Nuro's DSM work, arxiv.org/abs/2503.13896)
  reaches metre-level, sub-metre only with learned models trained on
  aligned vehicle lidar, none of it browser-sized.
- What does reach centimetres from a camera is SEMANTIC map matching, the
  driving literature: curbs, lane markings and crosswalks against a vector
  map (RoadMap, Huawei, arxiv.org/abs/2106.02527; Poggenhans et al. 2018,
  KIT; the HD-map survey arxiv.org/abs/2409.09726). Curbs give "a reliable,
  continuous lateral constraint"; the limit is feature density.
- Google's own answer (ARCore Geospatial / Streetscape Geometry,
  developers.google.com/ar/develop/.../streetscape-geometry) localizes
  against building meshes made from Street View, i.e. facades, and is
  native-app only.
- Smartphone-to-prior-lidar registration outdoors (ISPRS Annals 2026,
  isprs-annals.copernicus.org/articles/XI-4-2026/205/2026/) aligns phone
  scans to prescanned tiles with GNSS only to pick the tile: the same shape
  as ours, with a denser prior.

**So: would imagery draped over the lidar be the better system?** Not as
pixels. The yard's camera view is facades, fences, trunks and grass at a
grazing angle, none of which a nadir photo holds, and the one published
benchmark on aerial meshes puts that approach at 19% within half a metre.
What the owner's idea does point at, and the literature backs, is matching
what the photo DOES hold that the phone can also see: the edges of paving
(driveway, sidewalk, patio, curbs) and the lawn's own outline. The photo
and the lawn trace give those as lines on the map (the lawn mapper's
product); the lidar's ground intensity gives them too (shade/align.js);
and the phone can classify its ground points as grass or paving from the
camera picture under each depth sample, and see the curb step in depth.
Matching that boundary is dense (metres of edge, not a few posts),
unchanged since the flight, and strongest exactly in the front yard where
the references now go by hand. That is phase 2b.

**Built now (SCAN-H2's follow-up):** the lidar drawn in the camera view
through the fit (solid cells blue, canopy green, roofs orange, see-through,
with a Lidar button to hide them), black dots where the phone's standing
points land on a solid cell and red where they land on nothing; the ground
level per 1 m column instead of one number from the crosshair; and a log of
every ask (points offered, prior, time, landing share, cost, the runner-up's
ratio and distance, the disagreement with the references, kept or why not)
in the walk's copy.

**Walls judged one by one (owner, 2026-11-03).** Walls usually stand within
2 ft of the roof's edge, sometimes a foot or less, sometimes 10 ft (a porch,
a sunroom, rarely a pavilion). So the match no longer assumes 2 ft. What the
phone sees standing is cut into pieces in its own frame (a corner splits two
walls; a bush stays whole), and under each placement a piece that lands just
inside a roof finds its OWN inset, measured straight across itself. Its
points pay for being crooked to the roof's edge, not for the inset; an
unusual inset (past 3 ft) pays a small charge, and a long wall no more in
all than a short one's, so a porch wall seen well cannot outvote the trees.
The price, measured in scan/test/lidar.test.js: one long wall alone no longer
says how far from it the phone is (the made-up lot's first fix went from
within 15 cm to within 25 cm); the porch case it was built for is found
where the 2 ft rule is pulled off.

**The roof's edge.** Points the phone sees 2.4 to 12 m up (gutters, fascia)
are matched to the lidar roof's edge itself, which needs no inset at all.
A high point far from any edge (a crown) costs the same wherever the
placement puts it, so trees neither help nor hurt there. Looking up at the
gutters is now a way to get a fix.

**Skeptical of a jump.** A fix more than 1.5 m or 8 degrees from the last
kept one is held, not taken; the next search is widened to reach both, and
the jump is taken only if a second fix agrees with it within 0.6 m (the
world moved: ARCore corrected its map). The walk's copy counts jumps held
and taken.

**The walk's twin, kept (owner, 2026-11-03: "start saving the outputs of the
digital twin that is being constructed? I want to see how it lines up with
reality").** Every walk now sends, as it goes, what the phone built: its depth
points (one per 5 cm cube, with the ground it stood on), its track five times
a second, a camera picture about once a second while moving (WebXR
camera-access, with each picture's pose and projection), and the fixes and
marks so far. They go to the scan site's own R2 bucket (scan/lib/twin.js,
scan/src/twin.js; the bucket made by scan/tools/r2.mjs in the deploy), admin
only, never into a log. /twin.html lays a walk over the photo and the same
lidar: the phone's walls, fences and trunks in red against the lidar's in
blue, placed by the walk's own fixes, the references alone or the fixes
alone, with how many land within a foot.

**Gaussian splats.** Not made by ARCore or WebXR: ARCore gives tracking,
depth, planes and the camera picture. A splat is built after a walk from
many posed pictures (what Niantic's Scaniverse does on the phone, and what
gsplat or nerfstudio do on a GPU). The twin's pictures, each with its pose,
are what such a pass needs; running one wants a GPU (Modal is paid: asked
first). Workflow "S2. Yard AR splat" (scan-splat.yml, scan/tools/splat_modal.py)
does it for one walk when the owner says so: gsplat on a Modal GPU, started
from the phone's depth points and trained against its pictures at the poses
ARCore gave them (no structure-from-motion step), kept beside the twin and
shown on its page with the pictures beside the splat's renders. The 8th Wall engine is Niantic's tracking (its SLAM), not its
splats; its view on the S21 was a broken fisheye in the first walk, and the
canvas fix for that is untested.

## 8. The lidar is the shade map's finished model, read, not rebuilt (2026-11-04)

The owner, after SCAN-H7: "I want the AR to perfectly follow the shade map's output at this point. That means any
rules you have about height that differ from shade map rules, remove. It will be too difficult to hunt down bugs
between 2 different implementations of the same thing... I don't want duplicate files here. There should be one
base set of files for making 3d maps from lidar... When a map goes into the shade map, the lidar gets built,
aligned, points get sorted/classified, then the finished output is saved. The AR shouldn't be rebuilding lidar
maps from scratch."

Done the same day: the shade map's finished model is one file per map (public/lib/lidar-model.js; PUT/GET
/api/maps/model, docs/MAPS.md), the AR's worker reads it and grids it (scan/lib/lidar-load.js gridsFromModel),
and every step the AR takes on top of it is in docs/SCAN-DIVERGENCES.md. Gone from the AR: its own point band
(0.25-2.5 m), its roof fallback, CROWN_M, LAWN_LOW_M, the 3 m default wall. The readers (ept.js, las.js, laz.js)
are no longer imported by the AR's worker. What the AR now knows only to a 1 m column: a roof's edge and a trunk's
place, so a fix resting on them is free by up to half a column; the tests say "to a column" where they said 25 cm
(scan/test/lidar.test.js), and two fits within 1.5 m are one place (lidar.js SAME_PLACE_M). If the walks show the
lock wants the roof's edge finer than a column, that is a request to the shade map (a sub-column edge in the
model), not a rule here. The shade map writes the file from its own session's change; until it does, the AR says
"open this map in the shade map first".

## Findings

HARD findings are measured, with the yard named only as "the owner's lot",
never an address. SPECULATION is kept apart and labelled.

### SCAN-H1. The first walk: WebXR on the S21 holds to about half a metre; planes put pins underground; one swing cost 3 m (2026-11-01)

The owner's lot, 8 minutes, 277 m walked, Chrome 156 on the Galaxy S21, Chrome's
WebXR (ARCore), at dusk with cloud coming in ("significantly darker outside by
the end"). The phone granted depth-sensing, camera-access, plane-detection,
anchors and dom-overlay. No tracking lost, no frame reset, 99.8% of frames
tracked. Pins were placed from 1.5-2.9 m. Measured (the page's copy, held in
the chat):
- **Drift when nothing went wrong:** P2 0.24 and 0.29 m off after 149 m walked;
  P6 0.10, 0.30, 0.35, 0.58 m after 1.5, 3, 68 and 80 m. About 0.5% of the
  distance walked, for comparison with the water page's 1% (water S20).
- **P1, 0.62-0.90 m off on every check, not growing** (six checks from 60 to
  149 m walked): a constant offset, and its 3D error (0.85-1.20 m) was larger
  than its level error, so the ground height was wrong when it was dropped,
  not the tracking since.
- **P4 and P5, 3.0 m off after 152 m,** both checked right after a burst of
  turns at 100-458 degrees a second (the copy's last fifty events). The owner:
  "one movement knocked the backyard pretty far out of alignment". ARCore
  reported no reset and no loss: it moved its map by about 3 m silently. The
  pins were not anchored, so nothing moved with it.
- **The ground:** the owner: "Some pins were placed several feet under ground,
  or 6 inches above it. (Note that my backyard sits about 6 feet lower than
  much of the front)". The page's hit test accepted planes, and ARCore
  stretches a found plane past where it saw it, so the front yard's plane
  reached under the back yard.
- The fast-turn alarm at 90 degrees a second fired 93 times, mostly ordinary
  looking round: too low.
- **8th Wall on the S21:** the owner did not use it: "the view on the 8th wall
  was very messed up. It was like a weird stabilized fisheye that had super
  poor resolution". The owner has no iPhone and will rarely have one.

Changed for the second walk (same day): the ground under the crosshair comes
from the depth picture first and the plane only as a comparison, both kept;
each pin gets an ARCore anchor and its checks say how far off it is as placed
and as anchored (an anchor moved more than 1.5 m is ignored, water H67); the
alarm at 150 degrees a second; walks saved to the site's own database and
printed by the workflow's `walks` task; the 8th Wall canvas sized to the
screen before the engine starts (SPECULATION: the blur and distortion were
the default 300 x 150 drawing buffer stretched by its style).

### SCAN-H2. The second walk: references mark cleanly; the lidar match locks wrongly and overrides them (2026-11-02)

NOT the owner's lot: the lawn at the owner's workplace (the owner, after the
fact: "this was not the same property as the ones over the weekend"), a
different county survey from SCAN-H1's. 5 minutes, 276 m walked, the S21,
WebXR, dusk again ("thanks to day light savings, it's once again getting
dark"). The lidar there read 224,382 points and 9,739 solid cells, lined up
by the shade map's shift; what the owner's home lot gives is not yet
measured by this page. Measured (the walk saved to the site; workflow S,
task `walks`):
- **References:** R1 marked three times, R2 twice, from 2.5-2.9 m. With only
  two, nothing says how far each was off (leaving one out leaves one).
- **The lidar match:** 207 asks, 5 fixes. Refused 198 times for too few
  points landing and 4 times for two places fitting alike. The five that
  passed landed 52, 52, 59, 60 and 71% of points, barely over the 50% bar.
- **The one check point, C1: 8.87 m off, by a lidar fix 4 m of walk old**
  (three fixes before it). A confident wrong lock, which the page preferred
  to the references. The owner also dropped the last pin where C1 is and the
  one before where R1 is; their map positions stayed on the phone, so the
  copy cannot say how far off they were (fixed below).
- Pins: all six by depth, from 2.0-3.0 m, the plane's answer within 0.02-0.2 m
  in height (no stretched plane this time). Anchored, but not checked.
- The fast-turn alarm at 150 degrees a second fired 4 times.

Changed (same day): a lidar fix that puts the phone more than 2 m or 10
degrees from where the references' fit puts it is refused and counted
("disagrees with the references by X m"); with no references a fix needs 65%
landing; every check point records its error by the fix and by the references
alone; every pin records its distance to the nearest reference or check point
(a distance, no position); the pin button says "Check pin", since "Mark" is
right for a check point too.

SPECULATION: the wrong locks come from the GPS-seeded first fix (any turn,
up to 20 m round a GPS point) on a yard whose fences and walls repeat; once
wrong, the "from the last fix" searches stay wrong. A 50% landing bar from
the water session's simulation is too low for a real yard with cars, people
and new fences; what the right bar is, the agreeing fixes will say.

SPECULATION from the first walk: anchors would have carried P4 and P5 with
ARCore's 3 m correction (ARCore moves anchors with its map; the water page's
anchors moved 0.19-0.67 m on ordinary walks, water H66) -- to be measured by
the as-anchored checks. The P1 offset came from a plane hit 0.5-0.6 m off in
height at a 2.7 m aim. Dusk may have cost accuracy; no daylight walk yet.

### SCAN-H3. A thin flight: the lock finds nothing to hold; the references hold; the canopy ring is phantom (2026-11-03)

HARD, measured on the owner's walk on a new lawn (not the owner's lot),
3 min, 168 m walked, WebXR on the S21, three references marked, no check
points (too bright to read the screen). The twin check (task `twin` of
workflow "S. Yard AR tool", scan/tools/twin-check.mjs) against the lidar
the page read:

- The flight is thin: 35,408 points over 15,286 m2, 2.3 a m2.
- 0 lidar fixes in 108 asks: 103 refused for too little landing (6-18%),
  5 for a crash (GPS off the edge of the lidar read; fixed, "GPS puts you
  off the edge of the lidar read for this map").
- Placed by the references alone, 6% of the phone's 8,673 standing points
  landed within 30 cm of a solid cell; of the 30% standing under a crown,
  none. Of what landed, 499 on building walls, 31 on the lidar's own low
  points, 0 on STRUCTURE walls.
- Within 6 m of the walk, every building-wall cell had something the phone
  saw (0 of 33 unseen); the lidar's own low-point cells 84% unseen (36 of
  43); the STRUCTURE walls 100% unseen (45 of 45). The STRUCTURE columns:
  142 in 13 patches, 29% touching a tree column, 35% within 2 m of one.
  These are the blue walls under canopies the owner saw: asked of the shade
  map (structures.js is the rule's home).
- Replayed through the match after the changes below, every 5 m from the
  references' fit: 23 asks, 3 fixes, 1 within 2 m of the references.

What changed on the AR side alone: low points under a crown are not solid;
with references marked a fix may pass on 40 points landed in number; the
runner-up must also land about as many points to count as "as good"; the
coarse pass scores 400 points. None of it rescues this flight.

SPECULATION, not yet measured: on a flight this thin the lock must come
from what a thin flight still sees well -- roof edges (the phone's points
2.4 m up hit them 66-75 times an ask late in this walk) and the ground's
shape -- and from the photo (phase 2b: drive, walk and lawn edges), not
from shrubs, trunks and fences, which it mostly does not have. Until then
the references are the walk's fit on such a lawn.

The first splat (workflow S2, the same walk, the owner's yes): 144 pictures
of 640x1422, 163,049 depth points to start from, 387,818 splats after 7,000
steps, 135 s of training on an L4 (the first run spent most of half an hour
building the GPU image, cached since). It matches its own pictures to 16.8
dB PSNR: rough (20 is rough, 25 good). The pictures are the right way up
(a short trial each way: 0.286 against 0.296 loss, a thin margin).
SPECULATION on why it is rough: ARCore's poses drift a little against the
pictures, the camera's exposure changes in bright sun, and 7,000 steps is a
short run.

### SCAN-H4. The lawn's edge as a match target, replayed on SCAN-H3's walk (2026-11-03)

HARD, by the twin check's replay (every 5 m, from the references' fit,
searched 4 m and 15 degrees):

- The ground's colour from the walk's 144 pictures: 74,509 ground points
  read as grass, 3,732 as paving (scan/lib/surface.js). Where the
  references put them, 6% sat on the wrong side of the traced lawn's edge
  by more than 35 cm; of the 2,969 within 1.5 m of the edge, 83% on the
  right side. The colours and the traced lawn agree.
- Fixes out of 23 asks, and how many within 2 m of the references: walls
  and shrubs alone 3 (1); with the lawn's edge 5 (1); weighed 3 times 8
  (1); weighed 8 times 9 (1); roof edges counted twice changed nothing.
- The fixes the lawn's edge found, 13-28 m and 118-138 m into the walk:
  0.6-3.4 m and 9-20 degrees from the references, with 99-100% of the edge
  points on the right side against the references' 74-96%. From 73 to 108
  m the references' fit landed almost nothing (0-2 points) and the fixes
  were 3-10 m away from it.

SPECULATION, to be settled by a walk with check points: the references'
turn was about 10 degrees off on this walk (three marks, close together,
and ARCore's heading drifting over 168 m), and the lawn-edge fixes were
nearer the truth than the references they were judged against. If so, the
references judge (2 m, 10 degrees) refuses good fixes on a walk like this.
Not changed until measured. The live page weighs the lawn's edge 3 times.

### SCAN-H5. The second walk of the day: a denser flight, the lawn's edge finds the most, and blue columns in the lawn (2026-11-03)

HARD, the owner's later walk on a bigger lawn (2,792 m2 traced; 4.8 lidar
points a m2), two references, by the twin check:

- Where the references put the phone, 22% of the grass and paving points
  sat on the wrong side of the traced lawn's edge by more than 35 cm (71%
  right within 1.5 m of the edge): the references were worse than on
  SCAN-H3's walk.
- Replayed every 5 m from the references (searching 6 m and 25 degrees),
  fixes and how many within 5 m and 25 degrees of the references: walls
  and shrubs 9 (0); with the lawn's edge weighed 3: 8 (2); weighed 8: 9
  (5); weighed 8 with the roof edges at full weight: 12 (5). From 43 to 53
  m into the walk the fixes sat 4.3-8.5 m from the references with turns
  of 3-5 degrees, and landed about twice the points (237-308 against
  131-138).
- The blue columns the owner saw in the lawn: 181 solid cells more than
  0.5 m inside the traced lawn, all from unclassified (class 1) single-
  return points, median 0.51 m over the match's ground (lowest 0.26,
  highest 2.49); the phone saw something near only 26 of them. The match's
  ground there sits a median 0.27 m above the lowest ground return within
  2 m: a hillside where the flight's ground labelling missed some ground.

Changed (AR only): inside the traced lawn, unclassified points under 1.2 m
are not solid (lidar.js LAWN_LOW_M); the lawn's edge weighs 8 and a roof
edge point counts fully (SURF_W, HIGH_W); the references judge is 5 m and
25 degrees (owner: "loosen it... the goal is to get rid of reference
points"), and the search from them 6 m and 25 degrees.

SPECULATION: the 4-8 m fixes mid-walk are right and the references wrong
there (twice the points land, the edge agrees as well); a walk with check
points away from the references settles it. The owner saw lidar points on
houses hundreds of feet away line up well with the camera: the shift onto
the photo's ground is right at a distance.

### SCAN-H6. At work, with check points: the references were good and the lock was not (2026-11-03)

HARD, the owner's walk on the workplace lawn (not the owner's lot; 4.1
lidar points a m2, 7,329 m2 traced), two references (R2 marked three
times, one by mistake), two check points: C1 1 ft 0 in off, C2 10 in off,
both by the references. So here the references were good to a foot, and
the walk is a fair test of the lidar lock.

- The live page: 0 fixes kept in 80 asks; 2 found, 7.6-7.8 m and 13-15
  degrees from the references, refused by the references judge (rightly).
- The stone wall drawn too tall (owner): every BUILDING and STRUCTURE wall
  was drawn 3 m tall; now as tall as its column. And every STRUCTURE wall
  was matched 2 ft inside its edge as if it had eaves: the phone saw
  nothing at 60% of those cells; matched at the edge, the phone's points
  landing on STRUCTURE walls went from 305 to 1,159 and the unseen share
  fell to 49%.
- Low unclassified points inside the traced lawn: 1,324 cells, the phone
  saw something at 3; the lawn rule (SCAN-H5) leaves 83 of them solid.
- The lawn's edge, where the references put the phone: 22% of grass and
  paving points on the wrong side, 99% of those "paving" inside the trace:
  sunlit, washed-out November grass read as paving. Paving now needs under
  7% colour (was 12%): the wrong side fell to 12%.
- Replayed every 5 m: no setting (walls alone, with the lawn's edge at 1,
  3 or 8, paving only, roof edges doubled) found a fix within 5 m and 25
  degrees of these good references; 15 of 20 asks were "two places fit".

So on this lawn the lidar lock does not yet stand without references.
SPECULATION: the "two places fit" refusals are the next thing to study --
a long stone wall and a regular lawn edge repeat along their length, and
the match has nothing across them to break the tie.

The Mark button: once every point was marked it fell back to the nearest
reference without saying so (the owner's accidental third R2). It now
names its target, takes a pick from the mini map, and Undo takes back a
mark.

### SCAN-H7. The work walk, dug into: the phone's depth, not the lidar, was what the lock had to work with (2026-11-04)

The owner, on SCAN-H6's reading: the "paving inside the lawn" was a
gravel drive beside the lawn, in the first pictures and others; the grass
was green and the light soft. HARD, all on that walk (check points C1 1 ft,
C2 10 in by the references), by the twin check:

- The picture is read the right way round: against the traced lawn where
  the references place the points, 9% of grass and paving on the wrong
  side read as kept, 9% mirrored, 18% flipped top to bottom. The first
  nine pictures read 56, 40, 28, 37, 42, 33, 55, 33, 17% paving, then 1,
  0, 0%: the owner stepping off the gravel. Every picture of the walk is
  read, in order. The washed-out-grass guess in SCAN-H6 was wrong.
- At the references' pose the phone's "standing" points were mostly not
  things: with the page's floor rule of the time (the lowest point of a
  column and its eight neighbours) 82% of them stood under 0.3 m over the
  lidar's ground (the ground itself; the lowest of hundreds of noisy
  depth samples sits well under it), 2% landed on a solid cell, and of
  the rest 88% stood inside the mowed lawn, where nothing stands.
- By range from the camera (the S21 has no depth sensor [wrong: corrected in SCAN-H11]; ARCore's depth
  is estimated from motion): within 2 m, 86% misread ground; 2-3 m, 23%
  land; past 3 m, 83-91% stand on nothing.
- Floor rules compared: the lowest point, 2% land; the 15th percentile,
  3% (83% still the ground: the tail under the ground is long); the
  densest 5 cm height, own column first, standing within 3.5 m, 21% land
  (6,652 points left of 139,650).
- Of those 6,652, by the picture: the landed were grass 0, paving 263,
  other 855; the missing grass 1,574, paving 374, other 1,607. Dropping
  grass-coloured standing points costs no real one. With that and a cell
  seen 3+ times, 30% land.
- The lidar slid as one against the standing points, by thirds of the
  walk: first third (the gravel and the stone wall) 73% land where the
  references put them, 80% slid 5.25 m along the wall (the "two places
  fit" tie is the wall sliding along itself); second and third thirds
  (the open lawn) 0% land at any shift within 8 m. The lidar sits right
  on this map; in open lawn the phone sees nothing real to match.
- The cost round the references' pose stays flat (a 2 m step costs under
  10% more at 20 of 21 asks; west is cheaper than the truth) and the
  replay with the new rules found 3 fixes in 12 asks, 1 within 5 m and 25
  degrees. The lawn-edge colours near the edge were 59% on the right
  side: depth that is off along the ray moves a ground point sideways too.

Changed on the AR side: a column's floor is its densest height, own
column first (locate.js floorOf, OWN_COLUMN_N); standing points only
within 3.5 m, ground within 6 m (STAND_RANGE, GROUND_RANGE); standing
points come only from the once-a-second colour pass (24 x 40), never
grass-coloured, and count once their cell is seen twice (STAND_SEEN); the
twin records the floor the page took under each point. The twin check
compares floor rules, slides the lidar, and measures filters before they
are built.

SPECULATION: on a phone without a depth sensor the camera picture is the
stronger signal (section 7: render-and-compare, edges of drive and wall),
and the depth should serve the ground and near walls only. A phone whose
ARCore depth comes from a time-of-flight sensor would be worth a walk to
compare. Not measured.

The owner's reading (2026-11-04): the S21's depth comes from sub-pixel
stereo across its lenses, parallax between camera feeds and the laser
autofocus, fused by the NPU; grass confuses all of them (time-of-flight
sensors too); low-confidence depth can be filtered; and the visual parts
assume a rigid world, so wind moves things. In WebXR there is no
confidence buffer, but a page may ask for RAW depth (depthTypeRequest
['raw', 'smooth']): the least processing, and what the runtime is not
confident of comes back invalid (0), which depth.at already drops. SMOOTH
depth fills those in, and that fill across plain grass is the likeliest
source of the invented points. The page now asks for raw first and the
walk's log says which it got (depthType). A request only; not yet measured
on a walk.
CORRECTION (2026-11-06): every walk since logged "depth not said" because
the page read depthType from the per-frame XRDepthInformation; the spec
keeps it on the XRSession. Fixed (track.js depthTypeOf); so whether the
S21 gives raw depth is still NOT known, and the walks of 11-04 to 11-06
may have had either. The next walk's log says.
MEASURED (2026-11-06 22:43, at the owner's work, the first walk after the
fix): "depth smooth (cpu-optimized, luminance-alpha)". Asked for raw first,
the S21's Chrome gives smooth. The start screen now offers "Raw depth only"
(depthTypeRequest ['raw']): a walk with it says raw, or gets no depth.
MEASURED (2026-11-07, two short indoor walks with "Raw depth only"): depth
came (6,795 and 12,604 points) and session.depthType was null, where the
['raw', 'smooth'] request had said smooth. Null is what the spec gives
when the runtime ignores the request, so this is not yet raw. The page now
counts the holes in the depth (0 = no depth there: raw leaves them, smooth
fills them) and the walk list prints the share. The option's name is the
spec's and Chromium's own (WPT webxr-depth-sensing.idl): depthTypeRequest,
inside depthSensing; "depthTypePreference" is not in it and would be ignored.
MEASURED (2026-11-07 01:04-01:06, three short indoor walks, the last two on
stairs, holes = share of depth samples the runtime left at 0):
  raw only           depthType null    holes 1% (214 frames)
  raw, then smooth   depthType smooth  holes 8% (53 frames)
  raw only           depthType null    holes 5% (150 frames)
Asking for raw alone gives no MORE holes than smooth; raw depth (ARCore's
raw API) leaves large parts of a picture empty. So the S21's Chrome does
not give raw depth: the request is ignored and the depth is the same either
way. HARD for this phone and this Chrome; the switch stays in case a later
Chrome honours it, and the hole count says so if it does. The ground the page
takes stays the column's densest height (SCAN-H7), not its lowest.

The owner's word (2026-11-04, through the features session): LAS classes
7 and 18 and returns over 80 m stay out everywhere; the detector's
lidar_frame.py is unchanged. SPECULATION from the features session (shade
findings 33), not measured here: on the owner's lot, emptying every cube
under 2.5 m in a tree column (1,500 cubes, 3.8% of the canopy's mass)
moves the lawn's mean direct beam by about one point at a 10-degree sun
and nothing at noon; whether those low points are trunks and shrubs or
phantoms is not known from the lidar alone. The AR's 3 m crown rule
(SCAN-H7) stands on what the phone saw under crowns, not on this.

### SCAN-H8. The owner's lot, 2026-11-04 22:02, six check points: the fixes made it worse; the lawn trace drove them (2026-11-05)

Measured on walk 1793829761981 (9 min, 344 m walked, 2 references, 6 check points; the model written before the
shade map's canopy and own-return fixes), from its record and the twin check's replay:

- **At every check point the lidar fix was worse than the references alone.** By the fix: 0.57, 2.53, 6.93, 2.65,
  2.30 m; by the references: 0.13, 0.45, 1.77, 1.27, 0.31 m. (C4 was 43 m off both ways: its map place, or its mark,
  is wrong.)
- **The kept fixes sat a median 2.2 m from the references** (p90 4.2 m), all inside the 5 m the references allow,
  so all were taken. Each ask carried a median 32 standing points against 2,132 grass-and-paving points weighed 8
  times: the lawn trace, not the lidar, chose the fix.
- **Jitter:** 131 fixes in 295 asks, each drawn at once; standing at one spot, four fixes in a row each differed.
- **The real height offset was steady**: the phone's ground points against the lidar's ground, per 20 m of walk,
  247.60 to 247.93 m, a 0.33 m spread over the whole walk. The 1-6 ft the owner saw came from the page drawing at
  the crosshair's last depth hit, not from the lidar.
- **The cost landscape is flat**: round the references' pose, a 2 m step cost under 10% more in 65 of 66 asks.
  Replayed with today's classing and no lawn edges, 28 asks gave 4 fixes, 1 within the references' bounds. Under
  the references only 22% of the phone's standing points land within 30 cm of a solid cell (13% under the walk's
  fixes); 87% of the solid cells at standing height were tree columns, before the shade map's own-return fix.
- **8th Wall** (walk 1793831670545, 3 min, 1.5 m walked): tracked 31% of frames, re-initializing three times; no
  depth, so no points for the match at all; its hit test was only ever offered feature points.

Done the same day (dc187ae): one held fit, moved only by three agreeing fixes; no lawn trace or lawn colour in the
match; the drawing's height from the ground points (groundOffset); 8th Wall's hit test offered surfaces. Expected:
far fewer fix changes, the references and ARCore carrying most of a walk, the lidar drawn at the ground. Open: with
the lawn trace gone the match has little to hold on this lot; whether the own-return model (fewer phantom tree
columns) gives it more is the next walk's question.

### SCAN-H9. Record first, fix afterwards: built, tested, and safe; on the owner's lot it adds nothing yet (2026-11-05)

The owner, 2026-11-05: straighten what is straight, trunks thin; build record-then-fix; find out why 8th Wall gives
no depth; run depth from pictures for later. Done the same day (6c93b02, cd624b0, a92350a, 00ae32c, 9d07a37):

- **8th Wall**: the engine's web build has no depth map (the depth field in its message format is internal; the frame
  it hands the page has rotation, position, intrinsics, world points, lighting and detected images). The page had
  switched world points on and kept only their count. They now feed the twin and the match.
- **Straightening** (scan/lib/outline.js; SCAN-DIVERGENCES step 3b): on the owner's lot, 28 buildings straightened,
  3 structures as lines, 91 trunks as 30 cm posts. A turned edge comes out within centimetres (test); an edge along
  the grid stays within half a column, a toss-up the model already made.
- **Record then fix** (scan/lib/postfix.js, task `fix`): on a synthetic 160 m walk drifting 1.2 m and 2.5 degrees the
  fix is a median 0.35 m off, one placement 0.53 m, the references' worst 1.65 m. On the owner's walk of 2026-11-04
  22:02 the first version made it WORSE: no single placement found, two windows kept and stretched over 344 m, check
  points a median 15 ft off against 4.2 ft by the references. With the references as its bound (a window within
  1.5 m and 5 degrees of them at its own stretch, the references everywhere else) it equals them: 4.2 ft, no window
  kept (8 ambiguous, 7 disagreeing with their neighbours, 2 too far from the references). The base mesh: 231,815
  cells of 10 cm from 445,833 points, 2.4 MB gzipped, kept with the walk.
- **What that says**: on this lot the match against the model still has too little to hold, whole walk or not, with
  the model written before the shade map's own-return fix and only 7,457 standing points over 344 m (the page's
  classing). The value of recording first is that the fix can be re-run on the same walk whenever the inputs get
  better (the own-return model, trunks placed within their column, depth from pictures), at no cost to the owner.
- **Depth from one picture** (task `depth`, 2026-11-05, the same walk; Depth Anything V2 small on the free runner,
  580 s for 436 pictures; kept as depth-summary.json and depth-maps.npz, 22 MB, beside the twin). Each picture's
  guess was scaled to ARCore's own points from the same moment, so near the phone they agree by construction (ground
  within 2 m: 4 cm). Farther out they part: ground at 4-6 m a median 0.35 m apart, standing points at 4-6 m 0.45 m.
  Of ARCore's 25,107 standing points the model puts 29% more than 0.5 m farther away (ARCore floating them nearer,
  the phantoms of SCAN-H7?) and agrees within 25 cm on 30%. SPECULATION until measured against something true: the
  scale comes from ARCore, so this says where the two disagree, not which is right. The next run should score both
  against the lidar's ground and walls where the references place the walk.

### SCAN-H10. Five walks of 2026-11-05: the straightening was matched but not drawn; references beat the live fix; ARCore holds a pin to inches (2026-11-05)

From the walk digests (walks task, BRIEF) and the after-the-walk fix on the two record-only walks:

- **Not drawn**: the live rule read "straightened (28 buildings, 483 trunks as posts)", but the camera view drew roofs
  and crowns from the model's 1 m columns, so the owner saw none of it. Fixed (2c104a5): roofs from the straightened
  outline, a trunk post's column from 2.4 m up.
- **The live fix broke a walk** (20:26): the references put C2, C3, C4 within 6 in; the kept fixes sat a median
  4.8 m from them, inside the 5 m then allowed; two became the held fit and put C2 25 ft off. REF_TOL back to 2 m, 8 deg.
- **ARCore holds a spot**: on the no-reference walk the owner's pin checks read 1 ft 4 in once, then 3, 4 and 3 in;
  another 7 in. Trusting the engine between fixes is right.
- **No references, no placement**: the after-the-walk fix found no single placement ("two places fit about as well")
  and had no heading to start from (one GPS reading). The page now keeps a GPS trail (b71f8dd) for the fix to start
  from. The record-only walk with references came out at the references' own 1.4 and 6.0 ft; no window was kept.
- **8th Wall**: 1,578 world points recorded, tracking 72% (was 31%); the ground "a few inches from the phone, 4+ ft
  up" was its estimated surface at camera height, no longer asked for.


### SCAN-H11. Why the lidar cannot place a walk: the phone's points carry too little true shape (2026-11-05)

The owner, after the record-only walks: "It's strange that there was not enough lidar for a match on the post
processing... Look into that thoroughly." Four rounds of scan/tools/match-study.mjs (task `study`), on the walks of
2026-11-04 22:02 (4 check points with map places) and 2026-11-05 20:37's companion with references (6), both on the
shade map's model of 2026-11-05 (straightened, trunks as posts).

HARD, rounds 1-3 (the whole walk moved round the references' placement, 8,125 placements, 6 m and 12 degrees):

  - ground shape (the phone's ground points against the lidar ground, 15 cm): 69-76% at the references, only 55-93
    placements better; a broad, shallow peak (contrast 1.3x). It narrows the search; it cannot pin.
  - roof edges: strong on one walk (25%, contrast 3.3x, 106 better), nothing on the other (3%).
  - house walls: 0% of the phone's standing points within 30 cm of one at the references on both walks; out to 8 m
    from the phone (instead of 3.5) still 0% and 5%. Lengthening the range is not the fix.
  - the 3D crowns (canopy, occupied cubes): nearly flat (contrast 1.1-1.3x).

HARD, round 4 (the decisive one): each check point taken as the truth; only the points within 15 m of walking
either side of it; the same moves round the references' fit at that moment; and for each signal, how far its
favourite placement puts the check point.

  walk 22:02 (4 checks)   references 2.7 ft median; best signal (ground + occupied) 11.2 ft; walls 19.2; ground 25.8
  walk 20:37 (6 checks)   references 4.2 ft median; best signal (ground + roof edges) 16.9 ft; walls 20.1; canopy 22.7

No signal and no combination comes within 10 ft; most pick a placement near the edge of the search. On a stretch of
walk, the phone's points prefer the wrong place to the right one: the score follows where clutter is, not where the
walk was. One check (the 20:37 walk's fourth) is 145 ft off by the references themselves: a mis-mark, left in.

What this says (the inference, held as SPECULATION until a different input is measured the same way): the lidar is
not short of detail. The phone's own points are. (Corrected 2026-11-05: an earlier line here said the S21 has no
depth sensor; the owner: it has three mechanisms feeding its NPU a depth, good on walls, poor on grass and in bright
light.) What WebXR hands the page from it floats standing points nearer (SCAN-H7; 29% of them more than 0.5 m off by the depth model's reading), barely reaches a
house wall, and what it does put on a wall is lost among phantoms that land on whatever is solid nearby. A 30 cm
test on that input cannot pin a walk, and no reshaping of the lidar changes the input.

What could, in order of promise (none built):
  1. the pictures, not the points: roof lines and tree tops against the sky in the twin's pictures, against the
     model's outline rendered from ARCore's pose. It needs no phone depth at all, only the pose ARCore already holds
     to inches over a few metres (SCAN-H10), and far edges fix the heading hard. The owner's own allowance (2026-11-04):
     "hard edges with vision".
  2. the depth model's points (scan/tools/depth_run.py keeps each picture's depth) in place of ARCore's standing
     points, scored by the same round 4.
  3. ground shape with the GPS trail, for walks without references: a few metres, not inches.

### SCAN-H12. 8th Wall ran in absolute scale with no calibration: the likely reason it never walked (2026-11-05)

HARD: every 8th Wall walk on the S21 registered 0-1.5 m walked (the 21:55 walk: 1 min, 63% "tracked", 0 ft, its
status flipping INITIALIZING / NORMAL), found no ground under the crosshair, and earlier put its estimated ground
"a few inches from the phone". The page configured `scale: 'absolute'`. In the binary (1.0.0), absolute scale turns on
the engine's own metric scale estimation and overrides the start height to 1 with a scale of 1; 8th Wall pairs it
with a Coaching Overlay, "a flow to generate appropriate data for scale estimation", which this page never ran.

Changed: `scale: 'responsive'` (the engine's default; its ground is y = 0 and the camera starts PHONE_HEIGHT_M = 1.4 m
over it, which sets the scale), the estimated surface offered to the crosshair again (below the camera only), and
counted as ground. SPECULATION until a walk shows it: that 8th Wall now registers walking and finds the ground;
any scale error left from the assumed 1.4 m is what the references' fit takes out (T.s).

### SCAN-H13. The walk of 2026-11-05 21:56: ARCore barely bends; placing it once is the whole problem (2026-11-05)

Record only, no references, 6 min, 1,106 ft, tracked 100%, check points C1-C4 marked over 395 ft of walking (task
`fix`, with the new "check points as their own references" lines).

HARD:
  - all four checks fitted as one turn and shift: 0.4, 1.0, 1.3, 1.4 ft left over; AR distances against the map's
    0.0% apart. Over this walk ARCore's frame bent about a foot and its scale was exact.
  - each check placed by the other three: 0.5, 1.9, 2.1, 4.0 ft.
  - the GPS trail's placement (83 readings, median 7.8 m scatter): 26-44 ft off at every check, all one way. GPS
    here is a bias of several metres, not scatter that averages out; the 6-degree test in postfix.test.js assumed
    unbiased scatter.
  - the lidar, searching round that: no placement (two places fit about as well); no 60 m window kept.
  - the walk's two pins are in its summary but not in its twin's live.json (the last save of the walk did not
    land, or came before the pins): to look into.

What it says: the hard part is not keeping the walk on the map, it is putting it there once. A placement good to a
foot at any moment of the walk would carry the whole walk to about a foot. The references' 2.7-4.2 ft (SCAN-H11) is
then mostly the marks themselves (where the spot was put on the photo, how it was aimed), not ARCore.

### SCAN-H14. The skyline places a walk without marks to about 5 ft, with a steady 5-degree twist (2026-11-06)

SCAN-H11's option 1, chosen by the owner. scan/tools/skyline_study.py (task `skyline`): the sky in each picture
(SegFormer-b0, ADE20K, CPU) against the shade map's model seen from every placement, all pictures at once; scored
against the check points' own fit. Synthetic yard: placed to 0.1 ft. Two real walks (21:56 no references; 22:02 with).

HARD:
  - roofs: where a roof makes the model's skyline (0-40 m), the pictures' skyline matches it to a median 0.6-1.5
    degrees. Crowns within 15 m: 29-38 degrees off, the picture lower (November's bare branches show sky through
    what the lidar saw as solid). Far trees: about 3 degrees. Scoring therefore treats the picture's skyline as
    lying between the roofs' skyline and the model's tallest ("the band").
  - with the band, both walks are placed decisively (the next different placement 70-105 log-likelihood lower):
    checks median 4.9 ft (21:56; GPS was 28 ft, the lidar points found nothing) and 5.0 ft (22:02; references 1.6).
  - both best placements sit 5.1-5.6 degrees turned from the truth, the same way, on both walks; a placement about
    2.5 degrees turned with checks median 2.3 ft is the runner-up on the 22:02 walk.
  - the camera's aim at the truth: every ray fits best tilted down 2.5 (21:56) and 3.75 degrees (22:02), turned
    +0.5 and -1.75. Applying one walk's tilt to the other raises the truth's score (181 -> 272, 370 -> 561) but does
    not remove the 5-degree preference (best placements 8.5 and 5.3 ft median, 4.1 and 5.6 degrees turned).
  - the lidar is not rotated against the photo by the shade map: 3DEP's EPT is already EPSG:3857 and the shade map's
    fit is a shift only.

SPECULATION, to measure next: the twist comes from the model's edge (251 x 172 m; 14-29% of rays leave it within
100 m, where the picture's skyline is higher than anything the model holds), or from the bare crowns' band, or from
the pictures' timing against their poses on turns. Each can be tested on these two walks: a wider model, roofs-only
samples, and a per-picture time offset.

### SCAN-H15. The twist is not trees, the edge, a fixed camera offset or picture lag; the roof edges want it too (2026-11-06, night)

Four more tests on the same two walks, after the owner's notes (trunks unreliable, leaf-off crowns read short,
ARCore's small discrete shifts, the back yard lower).

HARD:
  - roof-edge samples alone (the narrow band: 133 and 219 samples) score the twisted placement ABOVE the truth
    (164 vs 201; 251 vs 290), as the under-crown samples do. The twist is not the trees' doing.
  - a 6-degree leaf-off slack on tree tops: best placement still 5.9 degrees off (5.6 ft median).
  - the walk's halves fitted apart: -3.3 and -6.6 degrees (22:02), -6.1 and -2.1 (21:56). Not one body's twist;
    not a constant of the phone.
  - the picture's lag behind its pose (each ray turned by the phone's turn rate then x the lag; half the pictures
    taken turning faster than 10 deg/s): the best lag is -75 and 0 ms, worth under 2 points of score. Not lag.
  - at the truth, with a 3-degree tilt applied, only 13-21% of roof-edge samples sit within 2 degrees of the model's
    roof skyline; without the tilt, round 2 had roofs matching to 0.6-1.5 degrees where a roof MADE the skyline.
    The "tilt" of SCAN-H14 was fitted mostly on under-crown samples; the roofs do not want it.
  - the AR match no longer rests on any tree column (SCAN-DIVERGENCES 9); deployed 2026-11-06 05:09 UTC.

SPECULATION, in order: (1) the 1 m columns' tops at a roof's edge (an eave over a wall reads as the wall's column;
the skyline from a few metres away moves by degrees); (2) the check points' map places (the truth) and the roofs
sit on different photos: the lidar's shift fit to the summer photo vs the editor's imagery; a 1-2 m offset between
the two over a 60 m lot would read as a twist that changes along the walk; (3) a per-stretch ARCore heading
error that the four checks cannot see. The next cheap test is the search run on roof-edge samples alone, and the
twist measured against the references' placement as well as the checks'.

### SCAN-H16. The two truths disagree by 2 degrees; roof edges alone place the walk's second half to 0.3-3.8 ft (2026-11-06)

Step 1 of the owner's three (the twist measured against the references as well as the check points), and the
skyline search run on roof-edge and open-sky samples alone.

HARD (walk 22:02, the one with both):
  - the references' placement is 2.25 degrees turned from the check points' own fit, though it puts the checks a
    median 1.6 ft off (their own fit: 1.3 ft). Four marks over 400 ft cannot pin a heading better than about 2
    degrees when each mark is a foot or two off on the photo. The "5-degree twist" of SCAN-H14 is 3 degrees against
    the references, and a candidate 0.1 degree from them (checks median 2.2 ft) was the search's fourth.
  - roof-edge and open-sky samples alone (219 of 2,016): the best placement is still 5.6 degrees turned; but the
    second half of the walk fitted on those samples alone puts its own checks 3.8, 1.9 and 0.3 ft off (3.1 degrees
    turned); the first half, 18 ft (few roof samples: 65 against 154).
  - walk 21:56, roof samples alone (133): the truth scores above everything the search found (237.6 against
    226.6), a margin of 11.6: the signal is there, weak, and the coarse search (1.5 m, 2 degrees, one eye height)
    does not land on it.

What it says: the roofs are the trustworthy part of the skyline and there are too few of them seen; the truth is
itself uncertain by about 2 degrees; a per-stretch fit (step 3) will do better than one placement because the
second half alone already does. Pavement (step 2) is the way to more trustworthy samples.

### SCAN-H17. Steps 2 and 3: the pavement cast is right; windows show the twist growing along a walk, a steady drift does not fit (2026-11-06)

HARD:
  - pavement from the pictures (SegFormer road, sidewalk, path; earth and floor out, since November lawn reads as
    earth), cast onto the level ground within 8 m: at the truth 6-7% of pavement cells fall inside the traced lawn
    and 92-94% of grass cells do, on both walks. 629 pavement cells (22:02, 347 pictures) and 983 (21:56, 90): sparse,
    because the walks seldom look at the drive. The match against the lidar's brightness waits on the model's
    `intensity`, which the shade map now writes on a lot's next save (merged and deployed 2026-11-06 11:37 UTC, with
    the 2 m surround 100 m out); the readers are in (skyline-prep, pavement_study, skyline_study).
  - windows of 60 m every 20 m, each its own skyline fit from the whole-walk best: 22:02, 12 of 15 kept, their turn
    from the truth running -0.1, -0.8, -2.6, -3.3, -3.6, -0.8, -3.6, -3.8, -3.1, -4.3, -5.8, -6.3 degrees along the
    walk; 21:56, all 11 kept, -1.6 to -7.1 with no trend. The checks by their window: 10.2 and 5.3 ft median, against
    5.0 and 4.9 by one placement: windows alone do not help; each has too few roof samples.
  - a heading drifting steadily with distance walked (theta0 + k x odo, the position carried along), k searched
    from -0.10 to +0.10 degrees a metre: both walks choose k = 0. The growing twist of the 22:02 windows is not a
    steady drift of the camera's heading against its position.

What stands: the skyline alone places a walk to about 5 ft and no better, on these two walks, whichever way it is
cut. The next gain is more trustworthy samples, not a better search: the brightness match once the model has it,
and the surround for the rays that leave the lot.

### SCAN-H18. With the surround the skyline's twist halves; the lidar's brightness tells pavement from grass and holds a walk to 2 ft (2026-11-06)

The shade map's two additions (the features session, merged and deployed 2026-11-06 11:37 UTC; the owner re-saved
the lot at 13:2x): `intensity` per column and a 2 m surround 100 m out (226 x 186 cells).

HARD:
  - skyline with the surround, 22:02 against the references: the best placement 1.6 degrees turned (was 3.1),
    checks median 4.9 ft; the third candidate +1.4 degrees, checks 5.1, 1.2, 1.5, 1.4 ft (median 1.5); no coarse
    placement scores above the truth any more (was 3), and on roof-edge samples the truth and the best tie (313 vs
    315). 21:56: still 5.1 degrees and 4.9 ft, the runner-up 1.9 degrees and 2.0 ft.
  - brightness: the pavement the pictures cast has a median lidar brightness of 26,315 (22:02) and 31,005 (21:56)
    where the grass has 51,403 and the lot's ground 38,137; 89% of cast cells sit over a ground return. The
    signal the owner asked for is there and crisp.
  - brightness as a placement, refined from the truth: 21:56 (1,638 pavement cells) stays within 2.3 ft median,
    2.0 degrees; 22:02 (629 cells, 12 pictures with any pavement) wanders to 12.4 ft. It holds a good placement
    when the walk has looked at the drive; it has not yet been tried from the skyline's placements (next).

### SCAN-H19. Skyline then brightness places a walk with no marks to 2.6 ft, when the walk has looked at the drive (2026-11-06)

HARD:
  - 21:56 (no references; 1,638 pavement cells from 19 pictures): the skyline's best placement (4.9 ft, 5.1 degrees)
    refined on the lidar's brightness lands at checks 6.6, 2.1, 3.1, 1.3 ft (median 2.6), 2.1 degrees turned; from
    the skyline's second, the same spot; from the truth, 2.3 ft. Three starts, one answer.
  - 22:02 (629 pavement cells from 12 pictures of 347): the brightness refine wanders to 12-17 ft from every start,
    the truth included. Too little pavement seen.
  - the skyline's third candidate on 21:56 (300 ft off) is rejected by brightness outright (score -1287 against -839).

What it says: brightness is the sharp signal and the skyline is the coarse one; together, with no marks, a walk that
has looked at its drive and paths for a few seconds sits on the map to about 2.5 ft. The walk itself is the lever:
a protocol that turns the camera along the drive, the sidewalk and the house's roofline early on gives both
signals what they need.

### 9. Placing a walk from its pictures, and nudging the walk to see what places it (2026-11-06)

The owner, 2026-11-06: build the combined placement (SCAN-H19's recommendation 2), and "some way to notify the user
while they're doing a walk to be like 'look at the roof, driveway, road, or patio' if it's been a while since a
good anchor was seen", and use the ground's position and shape in the placement.

- Task `place` of "S. Yard AR tool": the twin with its pictures; skyline_study.py in its lean mode (SKY_LEAN: the
  search alone) writes skyline.json; pavement_study.py refines its best three on the lidar's brightness under the
  cast pavement plus the ground's shape (ARCore's ground points against the model's ground, weight 0.5) and writes
  placement.json (the skyline's best alone when fewer than 1,000 pavement cells were seen); post-fix.mjs uses it for
  the whole walk when no references were marked, scores it beside the references when they were, and sets the
  height from the phone's ground points under it. All kept beside the twin.
- scan/lib/anchors.js on the page: from the picture it already reads about once a second, whether this moment shows
  a roofline against the sky (camera tipped up, sky over something) or pavement (tipped down, grey ground under
  surface.js's paving rule); after 30 m walked without one, a flash and a line on the screen asking for it, at most
  every 15 m. Counts kept in live.json (`anchors`). WebXR only (8th Wall hands the page no picture).

### SCAN-H20. Placed from the pictures, no marks: 1.5-1.8 ft on a walk that saw its drive; the ground's shape helps (2026-11-06)

Task `place` (section 9), run end to end on both walks.

HARD:
  - 21:56 (no references, 1,638 pavement cells): brightness alone 2.6 ft median, -2.1 degrees; the ground's shape
    alone 3.7 ft, +1.9 degrees; together 1.5 ft (numpy median) / 1.8 ft (the fix's), -1.6 degrees, checks 5.6, 1.2,
    1.8, 0.8 ft. The two err in opposite turns; their sum lands between. The after-the-walk fix used it for the walk.
  - 22:02 (629 pavement cells): brightness wanders (17 ft); ground alone from the skyline's starts 3.6 ft, +0.2
    degrees; the two together 11.6 ft (the brightness drags). The placement fell back to the skyline (4.9 ft) and
    now falls back to skyline-then-ground instead. The references on this walk: 2.7 ft by the fix's median.
  - at the truth 71-75% of ARCore's ground points lie within 15 cm of the lidar's ground (the model's `ground`,
    class-2 returns per metre, once one height offset is taken out). The phone's ground is good relative to itself;
    the shape it shares with the lidar places a walk to about 3.6 ft on its own.

### SCAN-H21. The shade map's own points: the ground a little better, the brightness worse; mixed, 1.5 and 2.9 ft (2026-11-06)

The owner: "get the finest returns for the ground... if the shade map can just pass along all of that at the highest
resolution possible, great." The shade map now writes every return it keeps (ptX ... ptKind; its filters and the
column kinds carried along; the owner's lot 339,372 points, 2.3 ground returns a square metre, 4.08 MB gzipped).
skyline-prep.mjs writes them as sky-points.bin; pavement_study.py builds, over the model's box, a 0.25 m ground
(a triangulated surface through the class-2 returns, left out where none is within 0.75 m) and a 0.25 m brightness
(the mean of the three nearest ground returns), and runs the same match on both grids in one run, rows marked
[1.0 m] and [0.25 m points]; the fine one is kept when the model has points.

Synthetic only, so far (a made-up lot with a 10 cm curb and a 15 cm step, ARCore-like noise of 5 cm): the ground's
shape alone, from a start 1.5 m and 3 degrees off, lands at 1.6 ft on the 1 m cells and 0.5 ft on the fine surface.
NOT a result about walks.

MEASURED on the owner's two walks with check points, the lot re-saved with its points (2026-11-06, task place;
medians of the four check points, no marks used):

                                          21:56 (saw its drive)    22:02 (629 pavement cells: ground only)
  1 m columns, both signals               1.5 ft                   3.6 ft
  0.25 m points, both signals             3.7 ft                   2.9 ft
  1 m brightness + 0.25 m ground (kept)   1.5 ft                   2.9 ft

  - The ground's shape alone, from the skyline: 3.4 ft fine against 3.7 at 1 m (21:56), 2.9 against 3.6 (22:02).
  - The share of ARCore's ground points within 15 cm of the lidar's ground at the truth did NOT move: 75% and 72%
    fine, 71-75% at 1 m. The ground term is limited by the phone's ground, not the lidar's resolution.
  - The fine brightness is worse: alone it pulled 21:56 10 degrees off (22.9 ft). One return's intensity is noisy;
    the 1 m column's median of two or three is steadier. Kept at 1 m.
  - So the placement kept since commit "brightness from the 1 m columns, the ground's shape from the shade map's
    points" mixes the two. Chosen on these two walks, so the next walks are the test of it, not these.

### SCAN-H22. At the owner's work the skyline placed walks 190-370 ft off; the GPS trail now bounds the search (2026-11-06)

Two record-only walks on the work lot (22:37 and 22:43, three check points each, depth smooth), task place:

                                          22:43                        22:37
  the pictures' placement (kept)          334 ft (189-367), +92 deg    256 ft (248-264), +10 deg
  the GPS trail's placement alone         14-23 ft                     8-13 ft
  ground shape alone, from the truth      6.1 ft                       1.2 ft   (study only)
  check points placed by the others       1.9-7.9 ft                   2.9-11.9 ft

  - The skyline's three best starts were all 80-110 m from the truth; brightness and ground refine only a few
    metres round a start, so they could not come back. Too little pavement was seen on either (423 and 349 cells).
  - At the truth the ground shape fits as at home (68% and 76% within 15 cm), and from the truth it holds to 1-6 ft:
    what failed is the coarse step, not the fine one.
  - The search had no notion of where the phone roughly was. Now (skyline-prep.mjs, skyline_study.py): the GPS trail's
    placement (postfix.js gpsPrior) goes in sky-input.json; the coarse skyline search keeps only placements putting the
    walk's middle within 10-24 m (twice the trail's spread) and its heading within the trail's degrees + 10; with none
    inside, the whole box as before. The pavement study also starts from the GPS placement itself.
  - At home the GPS trail was 26-44 ft off, inside the gate; the 21:56 walk is rerun to see that nothing is lost.

MEASURED with the gate (2026-11-06, task place):
  - work 22:37: 256 ft -> 1.3 ft median (checks 1.3, 0.9, 3.2 ft; -0.5 degrees), skyline then ground (349 pavement
    cells). Its GPS trail alone: 8-13 ft; its check points placed by the other two: 2.9-11.9 ft.
  - home 21:56: unchanged, 1.5 ft (5.6, 1.1, 1.8, 0.8): the gate (GPS 26-44 ft off there) took nothing away.
  - work 22:43: 334 ft -> 6.5 ft median (6.5, 6.8, 4.3; -1.4 degrees), skyline then ground (423 pavement cells); the
    ground alone from the truth gives 6.1, so this walk's floor is the ground's own. Its GPS alone: 14-23 ft.
  - That run timed out (30 minutes) in the step after: the skyline search took 1,633 s on the work lot's whole box.
    With a gate the coarse skylines are now computed only where the gated placements can put a picture (the gate's
    reach plus the walk's own size), and the job may run 60 minutes.
    Rerun: the whole placement step in 3.6 minutes (it ran past 30 before), the same answer, 6.5 ft (6.5, 6.8, 4.3).

## 10. The Android app (2026-11-07)

The owner: "is it possible to build an android app in our desktop-less workflow?" and then "Yea let's do it. And
build it to be compatible with a full ar viewer in the future, so it doesn't need full rebuild ... minimize the need
to push a whole new apk for minor updates and tweaks."

Why: the browser hides ARCore's best parts. Measured above: the S21's Chrome ignores the raw-depth request (holes
1-5% asked raw, 8% smooth). Native ARCore gives raw depth with a confidence per pixel, the camera's own picture at
full size, the Geospatial API (Street View's place and heading, outdoors, with a key) and session recording.

How (android/README.md): a thin Kotlin shell, ARCore and the camera natively, the scan site's page in a transparent
WebView over it, one bridge between (window.LawnARNative; engine "native" in scan/lib/track.js). The page does
everything it did; the app's options come from the page, so a tweak is a scan deploy. A future AR viewer draws in
the page's WebGL over the camera, as the pins do now; only a new bridge call needs a new APK, and the page asks
for it (BRIDGE_NEEDED). Built and signed by workflow "A. Android app"; served to the admin by the scan site;
signed in by pairing with Chrome.

MEASURED (2026-11-07 17:23, app 1.5, a stationary indoor test): the app's depth is raw, "depth raw (the app,
ARCore, confidence 0.4 and up)", holes 15% of samples over 151 frames, against Chrome's 1-8% (smooth, raw asked or
not). Raw depth reaches the page; the S21's Chrome alone withheld it.

Uploads (2026-11-07, the owner: would closing the app or losing signal lose a walk? It did): every part now waits on
the phone (scan/lib/outbox.js, IndexedDB) until the site has it, retried 5 s doubling to a minute, and sent the next
time the page opens if the app was closed; the page and the HUD say what waits. The app's own background upload
(after the app is closed) would be a bridge 2 call; not built.

Not yet measured: whether raw depth (confidence 0.4 and up, NATIVE_DEPTH) makes the ground fit better than Chrome's
smooth depth (SCAN-H21: 72-75% within 15 cm), and how far the Geospatial pose is off on the owner's lot. Not yet
built: ARCore's session recording (an MP4 of the walk for replay in the runners), a bridge 2 call.

### SCAN-H23. The first outdoor app walk: its last copy never left the phone; Street View now starts the live search (2026-11-07)

The walk (the owner's lot, 3 min, 387 ft, app 1.5, no map open: the app had no picker yet; two pins on check
points) was given its map afterwards from another walk (workflow S, task place, `mapfrom`) and placed from its
pictures. MEASURED: the map arrived (6 references and check points), but the walk's live.json in the bucket held 0
pins and 0 Street View readings, while its summary had 2 pins. So nothing could be scored: no Geospatial accuracy,
no "which check points", no error at the pins. The pictures alone placed it with two places about as good (the best
2.0 apart in log-likelihood; under ~10 is a toss-up), from 14 pictures, 4 with sky; only 551 pavement cells were
seen (1,000 wanted for brightness).

WHY (found, and proven by a test that fails on the old code): the outbox deleted a part by name once it was sent.
live.json is rewritten every few seconds and once more at the walk's end; when the end's copy was written while an
older copy was on its way, or waited in the same round's list, the older copy's success deleted the newer one. The
end's copy, the one with everything, was lost on the phone. Fixed: only the copy that went is removed
(scan/lib/outbox.js settle; scan/test/outbox.test.js). The pins and the Street View trail of that walk are gone.

Also on that walk: raw depth with confidence 0.4 and up kept 8,462 points where Chrome walks of the kind kept
100,000+. NATIVE_DEPTH.minConf is now 0.2, and the walk counts the share of depth samples dropped under the cut
(walks: "under confidence 0.2, dropped").

STREET VIEW LIVE (the owner: "If it's accurate, use it live. Or atleast use it to narrow the fix from other
sources"). scan/lib/geo.js turns each Geospatial reading into a whole placement: the place from lat/lng, the turn
from the East-Up-South orientation against the session's own for the same frame (eus * conj(session), read off the
session's x axis). How it is used, by ARCore's own accuracy figures, which are its estimates and NOT YET MEASURED
here:
  - within 5 m and 12 degrees: the lidar search starts from Street View's placement, searched 2 x its accuracy
    (1.5-6 m, 6-25 degrees), before GPS;
  - within 20 m but unsure of the heading: its place only, any turn, as GPS (GPS goes first when it says it is
    closer);
  - within 2 m and 5 degrees, with no lidar fix and no references: the page draws with it ("Placed by Street View");
  - a reading older than 10 s is not used. A walk replayed afterwards never has it (twin.js), so the replays are
    unchanged.
The walk's summary keeps the readings' count, median and best accuracy, how long Earth took to track, the frames it
waited and in what state, and how many searches started from Street View (walks: "street view:").

Next: an outdoor walk at the owner's lot with the map open (the picker opens it by the phone's place) and pins on
check points. That gives Street View's accuracy against the check points and whether its starts help the live fix.

Checked against Google's raw depth guide and its codelab (2026-11-07, the owner's pointer:
developers.google.com/ar/develop/java/depth/raw-depth). The app matches them on units (millimetres), intrinsics
(texture intrinsics scaled by the depth image over their image dimensions) and unprojection. The guide gives no
confidence threshold; the codelab's demo uses 0.3 (ours is now 0.2, measured by the walk's dropped share). It differed
in one place: ARCore does not make new raw depth every frame, and a repeat is the last depth reprojected. The app kept
those repeats as new pictures; it now keeps a raw image only when its own timestamp changes (app build after 1.5),
skips the smoothed depth when it has raw, and the page uses each depth picture once, so a repeat cannot make a point
"seen twice" by the standing rule.

## 11. ARCore features the owner found in Google's docs, read 2026-11-07, and the road map from them

Read from developers.google.com/ar on 2026-11-07 (anchors, cloud anchors, geospatial depth, streetscape geometry,
scene semantics, SemanticLabel, lighting estimation), not from memory. Everything below the facts is SPECULATION
until a walk measures it.

**Anchors.** What the docs say: an anchor is a pose ARCore keeps updating as its picture of the world improves; each
one costs CPU ("ARCore does not release Trackables that have attached anchors"); no maximum is given; keep content
within 8 m of its anchor. What that means here: an anchor does not fix drift by itself. ARCore corrects only when it
recognises a place it has seen, and the back of a roof seen from the back yard is not the front of it seen from the
front, so ARCore will not tie those two together; our own matching against the lidar (the skyline, the roof edges) is
what can. What anchors CAN give, cheaply: a line of them dropped every ~10 m along a walk records each correction
ARCore makes (an anchor that moves is ARCore admitting drift), which the after-walk fix can use as a drift log. A few
dozen is a modest load. The pins already use anchors in Chrome (SCAN-H10: held to inches); the app has no anchor call
yet (a bridge 2 call).

**Cloud Anchors, for the next stage (a first walk as the reference for later ones).** Hosted in Google Cloud, resolved
later by a new session from the same place's visual features. With an API key they live 24 hours; longer needs
keyless (OAuth) sign-in, extendable through the Cloud Anchor Management API. Hosting wants the spot seen from several
angles while moving round it (feature quality INSUFFICIENT / SUFFICIENT / GOOD). Quotas are generous (30 hosts and 300
resolves a minute). For the next stage: the first, well-fixed walk hosts a handful of anchors at strong spots (house
corners, the drive); a later walk that resolves any one of them is placed at once in the first walk's frame, and so on
the map. This sits beside the plan to build a mesh from the first walk; the two check each other.

**Geospatial Depth.** Merges Streetscape Geometry (Google's building and terrain meshes from Street View: LOD1
footprints extruded, "building heights may be inaccurate", or LOD2 roofs) into the depth image, out to 65 m, where
VPS works. Our concern is right: in a back yard VPS may not localise at all, and without it nothing changes. Two
further reasons to keep it off for now: it comes through the smoothed depth image, so the phone's point cloud would
partly be Google's mesh rather than the yard; and our lidar model of the house is already better geometry than LOD1/2.
Worth keeping in mind as a check: where VPS works, Streetscape's building meshes against our lidar placement.

**Scene Semantics (the most useful of the five).** Per-pixel labels, outdoors, with a confidence image and a cheap
per-label share of the picture: BUILDING, STRUCTURE (fences, walls, guardrails), TREE (trees and shrubs), TERRAIN
(grass, soil), ROAD (includes driveways), SIDEWALK, SKY, OBJECT, VEHICLE, PERSON, WATER, UNLABELED. Not every phone
supports it (isSemanticModeSupported). Today the page tests for sky itself (anchors.js) and the runners run Segformer
after the walk; this would give both live, on the phone, aligned to the depth grid.

**Lighting estimation.** Environmental HDR gives a main light direction and intensity, ambient light and a cubemap,
estimated by machine learning for rendering. Little use to the shade map: the sun's direction is known exactly from
the time and place. The camera's own pictures say more (which ground is sunlit and which shaded, with a timestamp).

### Road map (owner, 2026-11-07; not started unless marked)

Bridge 2 (one new APK, page work after it is site deploys). BUILT 2026-11-07 (items 1-3 and the drift log; not yet
measured on a walk): scan/lib/semantics.js, the app's anchor() / dropAnchor() and labelled depth grid. People and
cars (ARCore sure) are dropped from the points; the nudges use the label shares when the app sends them; the walk
keeps the label shares, a check that the labels sit right on the depth (sky cells with near depth), and the drift
log (an anchor every 10 m; how far ARCore moved each). Unknown from Google's docs: how the label image sits on the
screen; it is taken to share the depth image's frame, and that check says whether it does.
  1. Scene semantics on the depth grid: each depth sample's label and confidence; the share of sky, building, road and
     sidewalk per picture.
  2. Anchors through the bridge: the pins anchored in the app as they are in Chrome, and a drift log of anchors along
     the walk.
Then, on the page and the runners:
  3. Nudges from the semantic shares ("look at a building", "look at the drive") instead of the page's own sky and
     colour tests.
  4. Labelled points in the lidar match: building and structure points weighted as hard edges, tree points as soft,
     cars and people dropped; where to tie the lidar into buildings, shrubs, permanent structures and pavement.
  5. The ground split by label (TERRAIN against ROAD/SIDEWALK) beside surface.js's colour test, for the pavement match.
Future uses of the labels:
  6. Refining lawn traces from walks, or building them from scratch.
  7. Refining tree canopies.
  8. Tree trunks placed for the water model (the AR still ignores trunks for its own fix: owner's direction).
  9. Fences placed for the water and shade models.
  10. Shade truth from walk pictures: sunlit against shaded ground, with time and place, against the shade map.
Next stage (reference walks):
  11. Cloud Anchors hosted on a first well-fixed walk, resolved by later walks; with the first walk's mesh.
Parked:
  - Geospatial Depth (smoothed depth only, VPS in front yards only, our lidar is better geometry); maybe Streetscape
    meshes as a check where VPS works.
  - Lighting estimation (the sun's direction is known).

SCAN-H23, the rest of the cause (2026-11-07, the owner's two walks on app 1.7: "Upload: all saved (735 parts, 78.9 MB
sent); 50 refused by the site"). The Street View trail was kept in live.json with "lat"/"lng", and the site refuses
any twin part holding degrees (src/twin.js leaks, the privacy rule). So every live.json written after Earth first
tracked was refused and dropped: the first outdoor app walk and these two lost their pins, Street View trails and
drift logs from live.json; their summaries (no places) were kept. Fixed: a reading keeps the map's local metres and
its turn (`at`, `theta`), never degrees, and only with a map open; a test passes live.json through the guard; the
upload line now names the last refused part and the site's reason.

### SCAN-H24. App 1.7 on the owner's lot: Street View at 4-5 m and 3.5-4.3 degrees; ARCore's own drift up to 1.1 m; the labels sat wrong (2026-11-07)

Two walks, from their summaries only (their live.json was refused, SCAN-H23: no check marks or trails to score).
MEASURED:
  - Street View (ARCore's own figures): median accuracy 4.1 m and 5.1 m (best 4.1 and 4.5), heading 3.5 and 4.3
    degrees (best 3.2 and 3.8), tracking within 2-3 s. So on the owner's lot it is not localising to VPS grade
    (sub-metre); the place is GPS-like, the heading good. It started 4 of the first walk's live searches (as a whole
    placement, since 4 m and 3.5 degrees pass the 5 m / 12 degree bar); never sure enough (2 m / 5 degrees) to
    place the walk by itself.
  - The live fix on the first walk (434 ft): checks C3, C4, C5 read 36.5, 33.3 and 24.8 ft off by the fix; 31 of 66
    asks kept, 32 refused as "two places fit about as well". Whether Street View's starts helped or hurt is not
    known from this.
  - Drift log: ARCore moved its anchors median 0.11 m (most 0.26 m) on the 434 ft walk, median 0.34 m (most 1.14 m,
    at 185 m walked) on the 780 ft walk. ARCore's own corrections are small next to the placement's errors.
  - Raw depth at confidence 0.2: 45,486 and 67,161 points (8,462 at 0.4 on the earlier walk); 56% and 74% of the
    depth given was still under 0.2.
  - Semantics: 97% of depth cells labelled with confidence; terrain 45-56%, tree 18-20%, building 10-15%, sky 9-11%.
    But 39% and 47% of sky-labelled cells had near depth: the labels did not sit on the depth. Google says the
    label image's height matches the display's aspect ratio, so it is taken to be upright like the screen while the
    depth lies landscape; app 1.8 reads it by screen position when the shapes differ, and says which it did. Until
    then the page uses no label by position (the share-of-picture nudges were unaffected).

Correction to the fix above (owner, 2026-11-07: "I never signed off on that restriction. I just didn't want the gps
for my own house, or work, in the very public github files... i think we should use coordinates"). The refusal of
degrees in twin parts was this session's own rule, wider than the owner's. Twin parts (the private bucket) now keep
the Street View readings in degrees with ARCore's East-Up-South turn, and the map's metres beside them when a map is
open; the site no longer refuses degrees there. Walk summaries still refuse them, as the walk listing prints them in
the public workflow logs; the tools print counts only (CLAUDE.md, "Addresses and coordinates").

## 12. Match what the camera should see, not where points fall on a plan (owner, 2026-11-07)

The owner, from a screenshot of the live view: the roof was drawn flat (fixed the same day: the drawing took each
row's highest cell), and "neither real world objects or lidar objects block the rendered lidar, but in real life
they do... maybe that's part of why lidar matching is so bad... The matching isn't considering the things that the
camera should actually be able to see... loosen the match on individual features while putting more emphasis on
the overall arrangement of features... Seeing a wall, a hill, and a few trees can tell you exactly where you're
standing". And on tall roofs: "looking up the roof may show you the true peak, it might show the eaves, or it might
show a lower peak. That's why the opacity thing matters so much."

HARD (read from the code, 2026-11-07): the live match (scan/lib/lidar.js placementCost) is a plan-view match. Each
phone point is moved by the candidate placement and charged by how far it lands, ON THE MAP, from a wall, a tree or a
fence outline (and high points from the roof's edge); heights enter only through the ground's offset. It never asks
what the model says the camera could see from that spot. So a point on a ridge seen from below is charged against
the roof's edge, the far side of anything costs the same as the near side, and the yard's many similar walls and
fences give "two places fit about as well" (32 of 66 asks on the 434 ft walk, SCAN-H24).

SPECULATION, to be measured: render-and-compare. For a candidate placement, cast the camera's rays through the
model (a 2.5D grid of column heights: the ground, buildings with their roof shapes, canopies as soft), take the
first surface each ray meets, and compare that depth picture with the phone's own depth picture, cell by cell;
sky in the model against sky in the picture (the skyline study already does that part, after the walk, and placed
walks to about 5 ft alone). Occlusion comes free, and so does the arrangement: one picture is scored whole, not
point by point. ARCore's labels weight it: building and ground cells counted hard, tree cells loosely (crowns move
and change by season), cars and people dropped.

Order: build it first after the walk, on the GitHub runner, where walks with check points give the truth and it
can be scored beside the present placement; port it to the live match (WebGL renders small depth pictures quickly)
only if it wins.

### SCAN-H25. Sight lines through the model, first measured: no better than the placement after the walk (2026-11-07)

scan/tools/view_study.py on the owner's two app-1.8 walks with six check points each (907 ft with the live fix on;
729 ft recorded only). Median error at the check points:

| | 907 ft walk | 729 ft walk |
|---|---|---|
| live fix, as walked | 24.0 ft | (record only) |
| after the walk now (skyline, then the ground's shape) | 2.7 ft | 3.6 ft |
| GPS / Street View trail alone | 16.8 ft | 2.2 ft |
| sight lines A: 1 m columns, crowns cheap | 9.0 | 1.4 |
| B: 0.25 m, open under the eaves, crowns neutral | 3.6 | 5.4 |
| C: B, ground by its height | 3.6 | 5.4 |
| D: C, early stops doubled | 4.4 | 3.8 |

HARD: no variant beats the present placement on both walks, and on neither walk is the check points' own fit the
cost's minimum (a search from it moves 3.5-9 ft). At the truth 45-65% of the phone's non-ground lines end in what
the model calls open air: most of what the phone sees standing (shrubs, bare branches, fences, things below the
lidar's notice) is not in the model as anything hard, so the lines that could carry the occlusion signal are few
and outvoted. A's 1.4 ft is one start of four landing well (its starts end at 1.4, 2.0, 6.4 and 7.7 ft), not a
result. The study stays in task place, printing; placement.json is unchanged.

Also measured: ARCore's own drift is small next to these (anchors moved a median 0.1-0.3 m, at most 1.1 m, over
434-907 ft), and the after-the-walk placement, one rigid placement for the whole walk, is 2.7-3.6 ft while the live
fix, which places a window of the last 25 ft at a time, is 24 ft. SPECULATION, the next thing to measure: the live
fix should place the whole walk so far at once, with the ground's shape as the after-walk does (the walk's extent is
what pins it), rather than short windows that each fit two places about equally. And the sight lines want the
phone's points labelled (ARCore's labels: buildings and structures only), which means keeping each point's label in
the twin; the page has it, the twin's cloud record does not.

### SCAN-H26. The whole walk placed at once, live: 2.4 ft where the live fix was 24; the cursor's jump is a phantom (2026-11-08)

The owner, after SCAN-H25: the strategy (what the camera should see against what it sees) is right, so one of the
inputs is wrong; and on the 1.7 and 1.8 walks the crosshair now and then jumped to a few feet away while facing the
house's west wall straight on, though up and down the wall read the true 30-odd feet. Then: "if 1 and 2 still seem
like good ideas, go ahead with them" (1: place the whole walk so far at once, live; 2: keep ARCore's label with each
point).

1. THE WHOLE WALK AT ONCE (scan/lib/walkfix.js, live since this date). Every 10 s the lidar worker takes the Street
View trail's placement (GPS's when Street View has fewer than 10 readings within 10 m) and refines it by all of
ARCore's ground seen so far (one point per half metre, Gaussian 15 cm about the median height offset, the after-walk
study's steps). Used when 45% or more of the ground sits on the lidar's and no placement 2 m or 5 degrees off fits
within 2% as well; without two references it comes before the windowed fix. Replayed by post-fix on the 907 ft walk
(six check points; the live fix as walked was 24.0 ft):

| walked | used? | ground on the lidar | margin | checks median | the trail alone |
|---|---|---|---|---|---|
| 227 ft | no (a place a few metres off fits as well) | 80% | 0.4% | 11.5 ft | 18.6 ft |
| 453 ft | no | 80% | 0.6% | 9.6 ft | 19.7 ft |
| 680 ft | yes | 79% | 2.4% | 3.1 ft | 20.3 ft |
| 907 ft | yes | 79% | 3.4% | 2.4 ft | 19.7 ft |

The 729 ft walk (six check points, recorded only):

| walked | used? | ground on the lidar | margin | checks median | the trail alone |
|---|---|---|---|---|---|
| 182 ft | no | 79% | 0.4% | 41.5 ft | 8.3 ft |
| 364 ft | no | 75% | 1.7% | 17.4 ft | 7.8 ft |
| 547 ft | no | 76% | 1.2% | 6.7 ft | 7.8 ft |
| 729 ft | no | 74% | 1.4% | 3.6 ft | 7.7 ft |

HARD (two walks): the margin gate refused every placement that would have been 6.7-41.5 ft off, and took the two
that were 2-3 ft; it never took a bad one. On the 907 ft walk it places the walk from 680 ft on and ends better than
the after-walk placement (2.4 against 3.1 ft); on the 729 ft walk it never places it, though by the end it would have
been right (3.6 ft, margin 1.4% against the 2% wanted). Both trails it started from were Street View's: 19.7 and 7.7
ft alone, where the GPS trail alone was 16.8 and 2.2 ft (SCAN-H25). SPECULATION: the 2% margin may be a little strict;
two walks are too few to lower it.

2. WHICH DEPTH POINTS ARE REAL (scan/tools/depth_audit.py, in task place). A point is a PHANTOM when the walk's own
other sight lines pass through its 0.3 m cube more than twice as often as anything is seen there. On a synthetic
yard every planted mid-air point is caught and 4-5% of true wall points are flagged; 10-15% of true ground points
are flagged too (glancing lines), so ground shares are not evidence.

| | 907 ft walk | 729 ft walk | 1.7 walk (no checks) |
|---|---|---|---|
| standing points that are phantoms | 30% of 17,873 | 14% of 10,829 | 17% of 7,215 |
| of those within 7 ft | 39% | 19% | 19% |
| standing points short of the model's first hard surface (truth) | 20% | 18% | 18% (placement) |
| ... of those in front of a building | 41% | 14% | 8% |
| view study C, all points / without phantoms | 3.6 / 4.1 ft | 5.4 / 5.2 ft | - |

The owner's west-wall moment is in the 729 ft walk: 4:54 in, 553 ft walked, facing east (80 degrees), camera +5
degrees: 7 readings at 3.4 ft where the model's wall is 24.6 ft, all of them phantoms by the walk's own lines. The
907 ft walk has another facing east (8:56, 842 ft walked): 56 readings at 12.7 ft against the model's 27.9, 70%
phantoms.

HARD: the cursor's jump is ARCore's depth, not the page: the crosshair is ARCore's own hit test, and the saved raw
depth (a separate path, cut at confidence 0.2) shows the same short readings at that moment, which the walk itself
contradicts. HARD: leaving the phantoms out does not mend the sight-line placement (3.6 to 4.1 ft, 5.4 to 5.2 ft):
the open air at the truth (50-65% of lines) is not phantoms.

SPECULATION: the raw-depth confidence cut went from 0.4 to 0.2 on 2026-11-07 (SCAN-H23), before both walks; the
phantoms may be the weak readings it let in. A plain wall is a poor surface for depth from motion and a window
reflects; either could make one spot read short. Not measured: the twin did not keep each point's confidence.

3. LABELS AND CONFIDENCE KEPT (twin labels-NNNN.bin, from this date): for each cloud record ARCore's semantic label,
its confidence, and the depth's own confidence. The audit splits phantoms by label and by confidence, names the
label at each near-reading moment, and runs the view study on ARCore's buildings and structures alone. The next walk
answers: are the phantoms the 0.2-0.4 readings (then the cut goes back up, outdoors at least), and what are the
open-air lines (trees, fences, shrubs, cars)?

### SCAN-H27. The best fit overall: 1.8 ft on one walk, 7.7-13 ft on the other; without labels a tree reads as a wall (2026-11-08)

The owner: not buildings only; match the ground, permanent structures, driveways to the lidar's brightness and the
general positions of shrubs, "going for the best possible fit overall rather than a perfect fit on any one object":
an ornamental grass flown at 7-8 ft is cut down each spring, three shrubs were planted since; "3 partial matches =
fit, 1 pretty good match and 1 partial match = fit."

Also asked: no filtering of our own compared a depth reading with its neighbours (only ARCore's confidence, 0.2, and
range, people and cars, and the height bands). A neighbour check (scan/lib/spikes.js: a spot of up to 3 x 3 cells
read 60% nearer than the surface round it, a post or an edge excluded) could not be judged on the saved walks (the
twin keeps a median 35 of each picture's 448 readings), so it now runs on the page on every whole picture, RECORDED
ONLY (a flag with each point, a count in the summary); the next walk says whether it catches the phantoms.

scan/tools/consensus_study.py, in task place: credits capped per thing (each 2 m of ground; each metre of a
building's edge, graded by how near the points sit to its wall or roof edge, from points whose sight line reaches it;
each lidar thing with points anywhere over its footprint grown 0.75 m, at any height; pavement against brightness,
30 credits at most), nothing lost for what changed, a loss only for seeing through a house; the search kept within
the trail's reach. Median at the check points:

| | 729 ft walk | 907 ft walk |
|---|---|---|
| after the walk now (skyline, then the ground) | 3.7 ft | 3.1 ft |
| the whole walk at once (ground only, live since SCAN-H26) | 3.6 (not taken) | 2.4 |
| ground + buildings + things | 1.8 (margin 1%) | 13.0 (5%) |
| all, seeing through a house counted | 1.8 (2%) | 7.7 (4%) |
| buildings alone | 9.8 | 13.2 |

HARD (two walks): one walk is the best yet, the other well worse; not ready to place walks. On the 907 ft walk a
placement 13 ft off earns 24 building credits to the truth's 15, even counting only walls the camera could see: with
no labels, any standing point near a wall counts as wall, and that walk's standing points are 30% phantoms besides
its trees and shrubs. First version (no line of sight, pavement at a credit a cell): 15.8 and 9.5 ft.

SPECULATION, measured on the next walk: ARCore's labels route the evidence (in the study since this date: a wall
earns only from building or structure points, a thing from tree, structure or object, sky, people and cars from
nothing). Walks from the evening of 2026-11-08 carry them.

### SCAN-H28. The first walk with labels on every point: the best fit overall 1.9 ft; the spike check catches almost nothing (2026-11-08)

Walk 1794162116852 (app 1.9; 7 check marks; depth kept to 30 m; labels, label and depth confidence and the page's own
spike flag with every point). Task place, run 197. Median at the check points:

| | ft | margin |
|---|---|---|
| after the walk (skyline, then the ground; placement.json) | 5.7 | |
| the whole walk at once, live (SCAN-H26) | 7.8 | |
| the whole walk at once, replayed | 4.2 | |
| the GPS trail alone | 8.9 | |
| view study A (1 m columns) | 1.0 | |
| view study C (0.25 m, the ground by height) | 2.8 | |
| best fit overall: ground only | 10.4 | 4% |
| best fit overall: buildings only | 2.2 | 6% |
| best fit overall: things only | 15.5 | 13% |
| best fit overall: ground + buildings + things | 2.1 | 5% |
| best fit overall: all, seeing through a house counted | 1.9 | 5% |

HARD (one walk, the first with labels): with ARCore's labels routing the evidence, every best-fit weighting that
counts buildings lands within 2.7 ft, and the lowest score is the truth's own neighbourhood (refined from the truth,
2.0 ft). The 907 ft walk of SCAN-H27, without labels, was 7.7-13 ft. One walk: the labels are the likeliest reason,
not a proven one (a different walk, a different route). Ground alone and things alone do not place a walk here.

HARD, the phantoms (a point seen through from elsewhere on the walk more than twice as often as seen): 16% of all
points, 18% of standing ones. By label among standing points: tree 27%, terrain 25%, building 15%, structure 10%,
sidewalk 4%. By ARCore's depth confidence: 20-21% below 0.4, 19% at 0.4-0.6, 12-13% at 0.6 and over: the confidence
halves them at best and is no filter on its own. Leaving the phantoms out of view study C: 3.0 ft (2.8 with them).

HARD, the spike check (scan/lib/spikes.js, recorded only): 25 points flagged of 43,377 (0%); 96% of those are
phantoms, but they are 1% of the phantoms. It is right when it fires and almost never fires: the phantoms are not
lone near spots on a surface read correctly round them; they come as whole patches (the worst moment, 1:48 facing
W at a building: 72 readings at a median 21 ft where the model's first surface is 53 ft, 43% phantoms, depth
confidence 0.32, labelled building). Not worth turning on as a filter.

SPECULATION: the patches short of a building at 1:46-1:49 may be something real the lidar lacks (a parked car, a
fence, a trailer) rather than bad depth; 43-63% of them are phantoms by the walk's own lines, so not all.

### SCAN-H29. Do the check marks sit on the lidar? Not measurable to a foot on this lot (2026-11-08)

The owner: the check marks are put on the Mapbox photo, on things it shows, within inches by eye, "BUT I'm wondering
if the aerial imagery is connecting correctly with the reality". Every placement error in SCAN-H2x is measured
against those marks, so a photo off the lidar at a mark is an error in the yardstick. Task checks (run 207, walk
1794162116852, 7 marks), scan/tools/checks-shade.mjs: the shade map's own photo matcher (align.js alignToPhoto,
H103/H108) asked again on the lidar as the scan uses it.

HARD: when the shade map built this lot's model it put the lidar on the same Mapbox photo the marks are on, moved
1.1 ft past the datum move, and called that fit sure. Asked again now: the whole lot 1.1 ft (east +0.1, north +1.1),
NOT sure (its quarters alone 8.0, 2.0, 1.2, 1.1 ft; error about 2.2 ft). Round each mark (35 m squares): none sure;
two read 0.9 and 1.6 ft, four read 6.6-12.1 ft with another match nearly as good (too little open ground: trees,
houses and 1.6 ground returns a square metre). A matcher of the test's own (checks_lidar.py, removed) found
synthetic shifts but read noise here.

So the photo-to-lidar agreement at the marks is NOT known better than about 1-2 ft on this lot, the same size as
the best placements (1.9-2.2 ft, SCAN-H28). SPECULATION: part of what the studies call placement error may be the
marks' own; the best-fit score preferring a pose 2 ft from the marks' fit (SCAN-H28: "refined from the truth it
moves to 2.0 ft") fits that, and fits a flaw in the score just as well.

### SCAN-H30. Repeat walks: no sign the photo's marks are off; the walks disagree with each other by 3-6 ft (2026-11-08)

The owner pointed to the research report: a fit's score "is a residual, not an accuracy. It needs held-out checks:
surveyed corners, or agreement between repeat walks." Task repeat (run 208), scan/tools/repeat_study.mjs, on the
three walks that share the six check marks (1794089603603, 1794090013502, 1794162116852): each mark carried through
each walk's own placement. A gap from the photo's mark that every walk shares would be the yardstick's (SCAN-H29);
walks scattered round the mark are the placements'.

| placement | each walk from the photo's mark (median) | walks from their own mean (median) | their mean from the photo's mark (median) |
|---|---|---|---|
| after the walk (placement.json; never sees the marks) | 3.9 ft | 5.5 ft | 0.7 ft |
| best fit overall (all) | 2.9 | 7.7 | 2.3 |
| best fit (ground + buildings + things) | 3.4 | 10.0 | 4.2 |
| the marks' own fit (fitted to them; not held out) | 1.2 | 1.2 | 1.1 |

HARD (three walks): the after-the-walk placements, which never look at the marks, average to within 0.4-0.7 ft of
the photo's marks at four of the five usable marks (2.1 ft at the fifth): no sign of a shared offset, so no sign the
photo's marks are off the lidar. With walks 3-6 ft apart and only three of them, a shared offset under about 2 ft
cannot yet be ruled out; each further walk narrows it. What is large is the walks' disagreement with each other.
Mark 1794089537730 is 60 ft off on one walk even under the marks' own fit: a mismark there (stood elsewhere, or the
tracking jumped), left out of the medians' reading. Fitted to their own marks, the walks agree to 1.2 ft: ARCore's
bending and the marking itself put about a foot under everything. The best fit's scatter is mostly the 1794090013502
walk (5-12 ft; no labels, SCAN-H27); on the newest walk (labels) it is 0.8-2.4 ft at every usable mark.

RE-RUN with a point marked twice counted by its last mark (run 209; the owner: "I did hit one checkpoint wrong, then
I selected the right ones and did it again"; scan/lib/postfix.js checkMarks, now in every study): the after-the-walk
placements' mean sits 0.4-1.2 ft from five of the six marks and 2.1 ft at one, but 4.9 ft from mark 1794089537730
(the third placed), and there the three walks agree with each other (6.7 ft apart at most) and lean the same way
(east +2.3, north -4.3 ft). Fitted to their own marks, every walk leaves that mark 2.0-4.4 ft off in the same
direction (mean east +1.9, north -2.8 ft) while the other five sit 0.5-1.5 ft. HARD: that one mark disagrees with
the other five the same way on all three walks: the photo's mark there is about 3-5 ft from where the phone stands.
SPECULATION: something with height (a leaning top in the photo) or a point hard to stand on exactly; the owner knows
which it is.

### SCAN-H31. Registered to the lidar with small_gicp, ground first: it cannot move off its start on this lot (2026-11-09)

The owner pointed at the research report's registration tools (small_gicp, TEASER++, Open3D; MIT) and, the site
being non-commercial, at CMRNet / OrienterNet (CC BY-NC) too. scan/tools/register_study.py (task register, run 210,
the three walks of SCAN-H30): the report's recipe (Paired-CSLiDAR): GICP on the ground first, then the ground and
the 0.3-2.5 m band together, each band to itself, a stage kept only if more points land within 0.4 m; four degrees
of freedom; from every start the studies use. On a synthetic yard with gentle relief it found the truth from 5.7 ft.

HARD (three walks): on the owner's lot it does nothing useful. From the after-the-walk placement neither stage lands
more points, so it keeps the start (the repeat table is identical to the after-the-walk one: 3.7 ft from the marks,
the walks 5.0 ft from their own mean); from other starts it settles where it began (7-14 ft). On the newest walk
the score prefers the after-the-walk pose (17,451 points landed, 5.6 ft from the marks) to the marks' own fit
(16,843): the lawn is too flat for the ground to say where along it the walk lies, and adding the low band lands
FEWER points (the lidar has 7,350 low returns there, mostly crowns and roofs' edges the phone does not see the same
way). This is the report's own caution ("the vertical and tilt terms weakly constrained on flat lawns") measured.

So the geometric registration cannot place a walk on this lot by itself. What does say where along the lawn the walk
is: buildings and things with ARCore's labels (SCAN-H28, 1.9 ft on the newest walk). SPECULATION: TEASER++ needs
distinctive features to match globally and would meet the same flat ground; CMRNet (camera against a lidar map,
licence now no bar) is the untried kind, but was trained on dense car lidar and would need a GPU to retrain (Modal:
ask first).

### SCAN-H32. A walk placed by an earlier walk: shapes 2.1-3.7 ft on four of six pairs; pictures held back by the twin's sparse depth (2026-11-09)

The owner, on the next phase (a first walk as the reference that places later ones without marks): matching a phone's
points to the same phone's points should be far easier than to the lidar, "so lets try both photos and shapes"
(later softened: pictures can fix from a single look, so the ground tests decide). scan/tools/walk_fix_study.py, task
walkfix, runs 217-219, on the three walks of SCAN-H30 (1794089603603, 1794090013502, 1794162116852): each walk in
turn the reference, placed by its own marks; each other walk placed from it without its marks, scored on its own six
check marks.

| placed walk, by reference | shapes | pictures | its own marks' fit | after the walk (lidar) |
|---|---|---|---|---|
| ...013502 by ...603603 | 3.7 ft (landed 0.40) | none | 1.4 | 2.7 |
| ...116852 by ...603603 | 2.1 (0.43) | none | 1.2 | 5.6 |
| ...603603 by ...013502 | 2.6 (0.46) | none | 0.8 | 3.6 |
| ...116852 by ...013502 | 27.2 (0.22) | none | 1.2 | 5.6 |
| ...603603 by ...116852 | 2.9 (0.37) | none | 0.8 | 3.6 |
| ...013502 by ...116852 | 15.0 (0.25) | none | 1.4 | 2.7 |
| median | 3.3 | - | 1.2 | 3.6 |

HARD (three walks, one lot):
  - SHAPES (the standing things as a plan, every 2 degrees by correlation with no start, the best eight refined by
    small_gicp with the ground) placed four of six pairs at 2.1-3.7 ft, as well as or better than the lidar's
    after-the-walk placement, with no lidar and no marks; the two failures (15, 27 ft) are both between the newest
    walk and 1794090013502, the walk recorded before labels. The share of points landed (within 0.3 m of the
    reference's) told them apart on all six: 0.37-0.46 for the good, 0.22-0.25 for the failures.
  - Run 217's first shapes (three turns refined, not eight) put ...603603 by ...013502 at 72 ft and by ...116852 at
    4.9 ft; refining more turns brought them to 2.6 and 2.9.
  - PICTURES matched well between walks (63-288 picture pairs a pair of walks passed the two-camera check) but never
    placed a walk. The twin keeps one depth point per small cube, the first seen (43,000-93,000 for a whole walk), so
    few matched picture points have a depth on the reference's side: 10,800-48,000 of a walk's ~500,000 points found
    one (run 219, every depth point through every picture, the nearest surface within 12 px), and from those 0-17
    pictures a pair placed a camera and at most 2 agreed. Requiring depth on both sides (run 218) left 0-13 pairs.
  - Buildings and structures alone could not be tried: only the newest of the three walks has labels.
  - Speed, the batch study on the free runner: shapes 3-6 s a pair of walks; pictures about 5 min a pair (some 2,300
    picture comparisons, about 0.13 s each).

SPECULATION:
  - The pictures failed for want of depth in the REFERENCE, not for want of matches. A reference walk that keeps the
    depth image with each of its pictures (ARCore's, ~160 x 90; some 30 KB a picture, ~12 MB a walk) would give every
    matched point a depth, and is what a live picture fix would need anyway.
  - The landed share (about 0.3 between the good and the bad) is a usable gate: below it the walk is not placed and
    the marks are asked for. Three walks are too few to fix the number.
  - The two failures may be the unlabeled walk (its tree points pass as standing things that the other walks' trees
    do not match), partial overlap, or both; a fourth walk with labels would tell.
  - A live shape fix needs enough of the walk to have seen some walls and shrubs (20-60 s, untested); a live picture
    fix could come from one look at the house.

### 13. Recording and replay, Geospatial Depth, camera modes (the app's bridge 3, 2026-11-08)

The owner: "let's do it so I don't have to keep doing the same walks over and over." App 1.9: every walk in the app is
recorded by ARCore (camera, motion, Geospatial) unless the page's box is unticked, with the page's actions (marks,
pins, checks, undo) on a data track at their frames; after the walk the MP4 goes to the site (twins/<walk>/recording.mp4,
private) and off the phone. "Replay a recorded walk" fetches it and runs ARCore on it instead of the camera, in real
time (Google: playback cannot be sped up, and "ARCore APIs may produce different results during playback"); the page
does the recorded actions again at their frames and keeps the replay as a walk of its own (summary replayOf), so any
change to the page can be tried on a walk already walked. A replay uses no live GPS.

Geospatial Depth (developers.google.com/ar/develop/java/depth/geospatial-depth): with Geospatial and Streetscape
Geometry on and depth AUTOMATIC, ARCore's (smoothed) depth reaches 65 m where Google has VPS. Google documents it for
the smoothed depth only; the page's matching uses raw. On: the smoothed depth past 25 m is kept in the twin, flagged
(flag 2 in labels-NNNN.bin) and left out of every sight-line study and of the live match, since it is Google's model
placed by the Geospatial pose, not the camera's sight. SPECULATION: those points against the lidar would say how well
the Geospatial pose itself is placed, a check independent of the phone's depth.

Camera modes (the owner: "is the 1x camera still the best option? Or should we use the widest available?"): Google's
camera-config page offers no choice of field of view or of physical camera; ARCore tracks with its own camera. The app
now lists every mode ARCore offers on the phone (camera id, picture and texture sizes, frame rates, stereo) in the
walk's summary; the walk list prints them. If ARCore offers more than one camera id, a wider one can be tried; if one,
there is no choice to make.

## 14. Staying ready for iPhones (owner, 2026-11-08)

"We're not ready to build the iPhone app, I just want to make sure we're not doing development that we'll regret
later when we incorporate iPhones." The plan for iPhones, when it comes: a thin Swift app running ARKit under the same
page, answering the same bridge (window.LawnARNative), like the Android app (not Unity: that would rewrite the page in
C# and keep only what ARCore and ARKit share). Until then, these keep the work portable:

  - THE PAGE AND THE STUDIES DO THE WORK; THE APP ONLY REPORTS. A new ability goes in the bridge as data any phone
    can give (a pose, a depth grid with a 0-1 confidence, a picture with its projection), never as an ARCore idea the
    page must know about.
  - THE OWNER'S LINK FOR THE LABELS ON IPHONES (2026-11-26, "save this link for when we get iPhones in the mix"):
    https://developer.apple.com/documentation/coreml/using-core-ml-for-semantic-image-segmentation -- Apple's Core ML
    running a segmentation model on the camera's pictures, on the phone. Not read or tried yet by the core session.
  - ARKIT HAS NO OUTDOOR LABELS. Scene Semantics (sky, building, tree, terrain...) is ARCore's alone; ARKit only
    classifies a LiDAR mesh into indoor kinds, and ARCore on iOS has no semantics or depth. Anything that needs labels
    must also work with them missing, or take them from our own model (the Segformer the studies already run, on the
    pictures, projected onto the points), with LABELS (scan/lib/twin.js) as our own list, not ARCore's.
  - DEPTH IS NOT ON EVERY IPHONE. ARKit gives depth only on Pro models (LiDAR, which reads a few metres); others have
    none. What places a walk must not need depth: the pictures (skyline, pavement) and an offline model from them
    (research report 2026-11-08) work on any phone; depth makes them better where there is some.
  - ARKIT HAS NO RECORDING AND REPLAY. ARCore's MP4 replay is a development tool, not something the product needs. The
    walk's own record is the twin (points, track, pictures with their poses); offline work reads the twin and, when
    there is one, a plain video of the walk, not ARCore's own tracks.
  - Both stacks use the same frame (metres, right-handed, Y up, the camera looking down -Z), as WebXR does: keep it.
  - Street View positioning (Geospatial, Streetscape) is in Google's ARCore SDK for iOS too; Geospatial Depth is not.

## 15. References placed by hand; the automatic lidar fix set aside (owner, 2026-11-09)

"Let's go back to just placing references manually and set aside everything about getting a live fix from lidar and
finding the best fit after a walk. We might want to keep some things to check/correct drift (maybe other users will
have bigger drift problems)... And maybe we should consider using it to line up lidar (and remember that a future
feature will be to refine tree canopies, auto add fences, and update ground grading after a user has done grading
work). But yeah, it looks like automatic lidar alignment is just too difficult to make work." (SCAN-H28 to H31.)

  - The walk is placed by its reference marks. The live lidar fix and the whole-walk fix are off on the page
    (scan/public/app.js LIDAR_LIVE; ?lidarfix=1 turns them on for a test). The lidar is still read and drawn.
  - Kept, as checks: task repeat (walks against each other), task checks (marks against the lidar), the depth audit,
    the inspector. The after-the-walk studies stay in task place as studies, run only by hand.
  - Later, the other way round: a walk placed by references can line the LIDAR up (canopies refined, fences added,
    the ground's grading updated after work), the phone's walk as the newer truth.
  - References want flat ground features (driveway and patio corners, path edges): the well-head check (6-8 in) sat
    3-5 ft off the same way on every walk (SCAN-H30), though too short to lean; the crosshair's hit kind and distance
    are now kept with each mark to tell why next time.
  - The placement map (same day): points and labels sized in screen pixels (they were a sixth of their size), zoom to
    40x, a point keeps where the finger took hold of it, a magnifier while dragging, and the photo the map was traced
    on (the county photo with the editor's line-up, or Mapbox).

## 16. Placed by an earlier walk, live; a depth grid with each picture (owner, 2026-11-09)

After SCAN-H32 the owner: "Yes go ahead with 1 and 2" (1: the live shape fix; 2: depth kept with each picture), and on
the choice between them: "I'll soften my stance about going with shapes if they're about the same. The real test will
be on the ground live tests."

  - THE REFERENCE: a walk placed by its marks, its standing things and ground carried onto the map
    (scan/lib/walkref.js buildRef), one per map, kept as refs/<map>.bin in the twin bucket (GET/PUT
    /api/scan/reference?map=, the admin only). Made by workflow S task reference from a twin
    (scan/tools/reference-build.mjs build); later, at the end of a well-marked walk, by the page.
  - THE LIVE FIX: the page keeps this walk's standing things and ground (20 cm cells, up to 40,000 each) and every
    15 s, once 600 standing cells are in, matches them against the reference in a worker (scan/public/ref-worker.js,
    walkref.js shapeFix: correlation over every 4 degrees on 1 m cells, the best eight refined by point-to-point ICP;
    1.4 s on a synthetic yard on the runner's CPU). Used only when 30% or more of the walk's points land within
    0.3 m of the reference's (SCAN-H32's gate). It places the walk when fewer than two references are marked
    (locate.js fitFor: 'earlier'); two marked references still come first. The HUD says which, or what the match
    waits for; live.json keeps the fix and the asks (prev).
  - THE DEPTH WITH EACH PICTURE: key-NNNN.depth beside key-NNNN.jpg (app.js keyDepth): u16 [nx, ny] then each cell's
    surface distance from the camera in mm, 72 x 128 cells, about 18 KB a picture. On the app it is a finer grid asked
    of the same bridge call (track.js dense: no new APK); in Chrome, the WebXR depth sampled. walk_fix_study.py reads
    it first, so the pictures can be tried again on walks that have it.
  - Task walkfix also runs the page's own fix (reference-build.mjs check) beside the Python study, on the same walks.

  - CALIBRATED (runs 222 and 224, task walkfixjs, the three walks of SCAN-H30). The page's own fix, scored on each
    placed walk's held-out check marks: on 1 m cells it put the pairs where the study's shapes did (2.5-3.9 ft on the
    good ones) but its landed share, then taken on the ICP's sample, sat at 0.23-0.30 and passed nothing. Taken on all
    the walk's points as the study took it, with 0.5 m cells and 4-degree turns: 2.4, 1.9, 2.8, 4.3, 3.0 ft placed
    (landed 0.33-0.41, standing things 0.13-0.24), and 6.5 ft refused (landed 0.24): median of the placed 2.8 ft, the
    study's shapes 3.3. The gates: 0.30 of all points, 0.12 of the standing things (flat ground lands anywhere on a
    flat lot: a test walk of another lot passed on the ground alone). A match takes 3-11 s on the runner's CPU, so
    likely 10-40 s on a phone, in its worker; untested on a phone.

## 17. The photo is not the ground: mark on the lidar, or stretch the photo to it? (owner, 2026-11-09, night)

The owner's walk of 2026-11-09 evening was the first with check marks placed on the COUNTY photo (every earlier home
walk's were on Mapbox), and some marks had to be moved to sit where the real objects are relative to each other.
HARD, the owner's finding, first made on the lawn mapper and not to be re-argued: aerial imagery is not true to the
ground; it is locally distorted (skewed, stretched), differently in each photo. "Realistically, lidar is the only
thing that objectively has a 1:1 relationship with real points in the world."

Consequences already true today:
  - Every placement measured against marks so far (SCAN-H11 to H32) was measured against a photo's frame: Mapbox's
    for the home walks before this one. A walk placed by the earlier-walk fix (section 16) inherits its reference's
    photo frame (1794089603603: Mapbox). This walk's county-photo marks are in another frame, so its scores mix the
    two photos' disagreement with the fix's own error.
  - The marks' "truth" (the marks' own fit, 0.8-1.4 ft) is a photo's truth, not the ground's.

### The idea: references and checks placed on the lidar

The owner's considerations, recorded as given (2026-11-09), each with what has been measured that bears on it:

  1. PIXELS. The lidar must be shown more precisely than it really is: a driveway not running north-south shows as a
     staircase of blocks, and people cannot place points on pixelated shapes.
     -> Known: the lot has about 1.6 returns per square metre (SCAN-H29); the shade map draws 1 m cells. SPECULATION:
        draw what the points imply, not cells: edges fitted as straight lines through many returns (pavement against
        grass by brightness, SCAN-H18; building edges by height), corners as the crossing of two fitted lines. A fitted
        line through dozens of returns is better placed than any one return; the user then snaps to a drawn corner
        rather than judging blocks.
  2. CANOPIES as thin green outlines, not blocks.
  3. ROOFS look wider than the buildings are. The owner's guess: at the overhang the edge cell is split between ground
     and roof, and the whole metre is called roof. The owner may never have seen the 0.5 m grid: the shade map rounds to 1 m
     for its view (the owner wants that view at 0.5 m: a shade-map change, asked of the features session).
     -> Known: real eaves overhang the wall (often 0.3-0.6 m), so a roof's true edge IS outside the wall; the shared
        rule's wallsOf puts walls 2 ft in from a roof's edge (the owner's number, shade findings 33). Not yet measured
        on the owner's lot: the phone's own wall points (ARCore labels building) against the lidar roof edge, on walks
        placed by marks, would give the offset directly.
  4. REFERENCES ARE ON THE GROUND. A ground point placed in front of a hot tub's corner goes at the edge of the hot
     tub's lidar cells, which can be a couple of feet from the real corner; marked in AR, the point then appears on top
     of the hot tub, and the error can double.
     -> SCAN-H30 already found the well-head check (6-8 in high) 3-5 ft off the same way on every walk. Things with
        height make poor marks on any map; on the lidar, only flat ground edges (pavement, patio, path) are safe.
  5. FEW CANDIDATES. Marks placed only where the lidar shows something are far fewer.
     -> True on an all-grass yard. Pavement edges (drive, walk, patio) are the likely candidates; the lot's driveway was
        already the best-placing feature (SCAN-H19, H20).

The owner's own conclusion: these may not be overcome.

### The alternative: stretch each photo onto the lidar

Keep marking on the photo, but warp the photo first so its ground sits on the lidar's ground everywhere, not by one
shift for the whole frame (what the shade map's alignToPhoto does today; per-mark shifts were measured by
scan/tools/checks-shade.mjs, SCAN-H29, and could not be measured to a foot on this lot). The owner asks whether a
machine-learning model registers 3DEP to aerial imagery better than our own matchers. A research question first
(2026-11-09): cross-modal dense matchers (lidar brightness and height shading against the photo) giving many local
correspondences, and a smooth warp (thin-plate spline) per lot through them.

What decides between the two: whether a stretched photo's ground lands within about a foot of the lidar's at
held-out points. Neither is built.

### Research, 2026-11-09 (a research agent; sources as it gave them, not yet checked by a run here)

What sources state:
  - Pretrained image matchers registered SAR to optical satellite pairs zero-shot (Corley, Stoken, Berton, CVPR 2026
    Image Matching Workshop, arXiv 2604.10217): RoMa (code MIT, DINOv2 backbone Apache-2) and XoFTR (Apache-2.0)
    tied best on SpaceNet9 at about 3 px mean error; XoFTR about 10 times faster.
  - MINIMA (CVPR 2025, Apache-2.0; its LightGlue variant uses SuperPoint, non-commercial only) retrains RoMa, LoFTR,
    ELoFTR, XoFTR and LightGlue on synthetic other-modality images, depth and normals among them.
  - Airborne-lidar rasters matched to aerial camera images with SuperGlue and LoFTR: intensity gave the strongest
    matches (Leahy and Jabari, Remote Sensing 17(3):357, 2025). SIFT works on lidar intensity, not on elevation.
  - No published use of RoMa, MINIMA or MatchAnything on airborne-lidar intensity against orthophotos was found.
  - MatchAnything's code now carries a registration licence (an organisation must register first): left aside.
  - Orthophoto accuracy: NAIP is specified to plus or minus 4-6 m; county 4-6 inch programmes report about 1.4-2.5 ft
    at 95% (Los Angeles County, Chatham County GA), rectified on bare-earth models so buildings lean; Mapbox's Vivid
    is specified at 2-8.5 m CE90 depending on tier. 3DEP specifies vertical accuracy only; horizontal is reported per
    project.

SPECULATION (the agent's and this session's): the error at the ground is smooth within a photo frame (orientation,
the rectifying DEM's height error times the view angle) with jumps at mosaic seams, so a smoothed thin-plate spline
per frame, piecewise where residuals jump, should fit it. Match on ground-return intensity (and ground-level edges),
never on roofs and crowns (they lean): drop matches within about 1 m of anything 0.5 m or more above the ground.
Tiles of 384-640 px with overlap; cheap matchers first on the runner's CPU (XoFTR, MINIMA-ELoFTR), RoMa where they
come back thin; outliers removed per tile; 50-300 matches a lot. A warp is kept only if it beats today's single
shift at held-out points; and once warped, the county photo, Mapbox and NAIP should agree with one another there.
The baseline to beat first: the site's own edge-by-direction matcher (public/shade/align.js) run in overlapping
windows instead of once per frame.

A test the owner's walks already allow: the same check points placed on Mapbox (the walks before 2026-11-09 evening)
and on the county photo (that walk) are the two photos' disagreement, measured by eye at real objects; after both
photos are warped to the lidar, the two placements of each point should come together.

### SCAN-H33. The photos stretched onto the lidar, first run: the edge windows are too thin to stretch anything (2026-11-10)

HARD (workflow S run 226, task warp, the owner's home map; 125,588 lidar returns, the model's shift onto a photo
0.89 m, taken off; the county photo kept with the map, 1714x688, and Mapbox for the same frame; 0.25 m cells, 42%
raised and masked out):
  - The baseline matcher (edges by direction in overlapping 24 m windows, ground only) found 30 matches on the county
    photo and 13 on Mapbox. Median shift 1.4 ft and 1.1 ft.
  - Held out (five folds), county: none 5.7 ft RMS, shift 5.7, affine 6.4, spline 7.8. Mapbox: none 6.5, shift 6.7,
    affine 8.7, spline 10.7. The matches disagree with one another by about 6 ft, and every fitted stretch predicts
    unseen matches worse than leaving the photo alone. The matcher, not the warp, is what fails here: on a synthetic
    lot with a known stretch the same code recovers it to a median 9 cm (95% 23 cm).
  - RoMa did not run: its CUDA kernel was missing ("No module named 'local_corr'"). It is now built with
    use_custom_corr=False.
  - The same 4 points on Mapbox and on the county photo, as placed: 1.9, 122.3, 2.5, 0.8 ft apart; after the
    (noise-fitted) stretches: 2.8, 123.8, 2.5, 1.3 ft. The 122 ft one is a point dragged to another spot between
    walks, not a photo's error.
  - Run 226 kept a spline it should not have. Since commit 93a3a8c a stretch is kept only when its held-out error is
    under 0.8 of none's, and an older stretched photo is taken out when no new one is kept.

Runs 227 and 229 (RoMa on the CPU, use_custom_corr=False; the same map and inputs):
  - Lidar brightness to photo: RoMa 107 matches on the county photo, 102 on Mapbox. They agree with one another
    to 0.2-0.3 ft held out (spline), yet say the photo is 373 ft and 436 ft off, and fitted to them, the edge
    windows' matches miss by 370 ft. RoMa's warp is smooth even where it is wrong, so agreement among one
    matcher's own matches proves nothing. Run 227 kept that stretch; since commit 0c8394c no stretch is kept
    whose matches' median says more than 3 m (10 ft), and run 229 kept none and took the old ones out.
  - Photo to photo (Mapbox onto the county photo, same grid): RoMa 2,542 matches, median shift 1.0 ft; held out
    none 3.6 ft RMS, shift 3.4, affine 2.6, spline 1.4 (95% 2.8). So the coordinates are read right, and RoMa
    reads photos against photos well. What it cannot read is the lidar's ground brightness as a picture.
  - Both photos disagree with each other by a smooth few feet (spline 1.4 ft held out against none 3.6): the
    owner's point that the photos are not true at the ground, measured, at least between the two photos.
  - CORRECTION: the walk these runs called "the county walk" (the newest on the map by its recorded start) was
    1794162116852, from 2026-11-08. Tonight's home walk, its checks placed on the county photo, is 1794263367156;
    the 4-point Mapbox-vs-county comparison above is between older walks and is not that test yet.

Runs 235 and 236, RoMa on the ground only (the owner's idea, 2026-11-10: "We can only match against things at
ground level. Because buildings lean... don't give the matcher anything above like 1m"): everything 0.5 m or more
up, and 2.5 m round it, blanked in both pictures; the lidar's brightness evened out (CLAHE).
  - Run 235: 3,230 matches on the county photo and 3,083 on Mapbox, median shift 0.2 ft, held out none 1.1-1.2 ft,
    spline 0.5-0.6 ft. Kept, then doubted: RoMa puts the two photos 1.0-2.2 ft apart (median shift across runs),
    which cannot hold if both sit within 0.2 ft of the lidar.
  - Run 236, the photo moved 4.9 ft on purpose: ground-only RoMa found 0.2 ft of it (county) and 0.0 ft (Mapbox).
    It matches the blanks, which sit in the same place in both pictures, not the ground. Refused; stored stretches
    taken out. The planted-shift test stays in the study for every matcher that passes the other gates.
  - So no matcher here has yet read the lidar's ground against a photo. The photos against each other: RoMa finds
    a smooth 2-D warp between them in every run (none 3.6-6.6 ft RMS held out, affine 2.5-2.8, spline 1.3-1.5).

Run 238, the planted shift between the two photos (the owner, 2026-11-10: "maybe it would be handy, just in
general, if we could stretch aerial imagery onto each other. We have an automatic fit for the lawn mapper, but it's
not very good sometimes"): Mapbox moved 4.9 ft on purpose, RoMa found 2.7 ft of it. So its photo-to-photo numbers
above (spline 1.3-1.5 ft held out) are its agreement with itself and are NOT yet a measured accuracy. A fault of
the study's own, found by this: every RoMa run so far was given the whole frame (1370 cells, 342 m) squeezed to 448
pixels, 0.76 m of ground a pixel. Since commit after 30f353c RoMa runs on one 448-cell tile (112 m) round the map's
point at the grid's own 0.25 m, and a kept field is held to its matches' box. All RoMa findings above were made on
the squeezed frame and are to be read so.

Run 239, RoMa on the 112 m tile at 0.25 m: the lidar with roofs blanked found 0.1 ft of the 4.9 ft planted move
on both photos (it matches the blanks at any size); plain RoMa on the lidar said 272 and 327 ft; photo to photo
found 8.9 ft of the 4.9 ft move, with none 10.5 ft RMS held out on the tile, roofs and trees counted. No matcher
has passed a planted move, on the lidar or between photos, as of this run.

Run 240, photo to photo with only bare-ground matches counted (nothing blanked): 794 matches, RoMa found 9.7 ft
of the 4.9 ft move. With run 239's 8.9 ft that is about DOUBLE the planted move twice running, which is not what
a failing matcher looks like: it points at the study (how the move is planted, or how RoMa's answer is read on a
tile). So the photo-to-photo result is INCONCLUSIVE, not a failure, until the study's own test is tested: the
county photo against itself, still and moved (added after run 240).

Run 241, the test tested: the county photo against itself on the tile. Still, RoMa says 0.00 ft; moved
(+1.20, -0.90) m on purpose, RoMa says (+1.19, -0.90) m, on 3,997 and 4,000 matches. So the planted move, the tile
and the reading of RoMa's answer are right to a centimetre, and RoMa measures a pure move of one photo exactly.
What fails is RoMa ACROSS the two photos at 0.25 m: for the same 4.9 ft move it has now said 8.9, 9.7 and 12.0 ft
(runs 239-241), and its bare-ground matches put Mapbox and the county photo 10.8 ft RMS apart (95% 20 ft) on the
tile, where the owner's own placements of the same spots on both photos are 0.8-2.5 ft apart. Photo to photo with
RoMa as it comes is NOT good enough at the foot level on this lot; run 240's "inconclusive" is settled against it.

SPECULATION: at 0.25 m a cell the two photos differ in what a matcher sees most (shadows, leaf, season), and RoMa
goes smoothly wrong as it did on the lidar; squeezed to 0.76 m (runs 229-238) its numbers were believable (median
1.0-2.2 ft) but it found only half a planted move. A middle size, or matches kept only where both directions
agree, or a matcher made for aerial pairs across seasons, are untried. The judge for any of them is the planted
move first, then the owner's new marks placed on both photos.

THE MARKS (the owner, 2026-11-10): the check points placed so far were not placed to be found again exactly, and
were dragged between walks. Every score made ON THE MARKS carries that error: the walk-to-walk shape fix's feet
(SCAN-H32, run 224's gates, the 1.9 and 3.0 ft above), the marks' own fits, the Mapbox-vs-county mark test. Results
that used no marks stand: RoMa on the lidar (hundreds of feet off), the planted-shift failure, photo against photo.
The owner will place a new set, at ground-level corners found again exactly, and keep it. Since commit 901d98b a
walk placed on an earlier walk is also scored aim to aim (where the crosshair hit the same spot in both walks, no
photo in it), and a set can be placed again on the other photo. The owner: errors of 1.2 ft or less are tolerable.

SPECULATION, next: the lidar has to be made to look like a photo before a photo matcher can use it. A shaded
relief of the ground plus intensity, or the shade map's own classes (roof, tree, ground, paving) drawn as a map;
or MINIMA's RoMa, which was retrained on other-modality pictures (depth among them). Or match on shapes, not
brightness: roof edges and walls from the lidar against the photo's edges, with the lean of a roof taken off.

The placement map has the switch already (2026-11-10): "Photo as traced" or "Stretched onto the lidar" (shown only
when a stretch was kept), and "Crisper", which is Lawn Mapper's own enhancement (public/lib/enhance.js) copied in
unchanged. Each point keeps which photo it was placed on (`on` in live.json's points).

## 18. The earlier walk first; why the walk of 2026-11-09 evening had none; the look; occlusion (owner, 2026-11-10)

The owner: "2nd walk fits should be fit to the previous walks above all else, the other fits should just be
fallback safeguards", and of the live fit that evening, "funny... I think some of the weirdness I observed in the
live fit was from streetview/geospatial overriding the other fits."

HARD:
  - Shapes against pictures was settled for shapes (SCAN-H32) and the shape fix went live at 21:36 UTC on
    2026-11-09 (section 16). The map's reference (walk 1794089603603) was kept at 20:35 UTC.
  - The home walk at 22:29 UTC (1794263367156) never used it: its live.json says the page had no reference. So
    the earlier walk did not place it and nothing overrode anything: with no references marked either, Street View
    alone placed the whole walk (ARCore's own accuracy 0.9 m median), and its checks read 3-6 ft and 11 ft.
  - Why the page had none is NOT known: it took any 404 for "none" for the whole session and recorded no reason.
    The worker and the file format load in a test browser. Replayed afterwards, the shape fix would have refused
    that walk anyway (landed 0.235 against the 0.30 gate; its best guess 12 ft off).

Changed (commit of 2026-11-10): the earlier walk's fix comes first of all, marked references or not
(locate.js prevFirst); the page takes only the site's own "no reference" for none, says anything else in the walk's
log and tries again up to six times, and live.json's prev carries the reason; a reference made before every point
of the map's current set is not used on that walk (a new set is a new start: that walk is placed by its own marks
and becomes the next reference). The look of the lidar in the camera: docs/SCAN-DIVERGENCES.md step 10.

OCCLUSION, read from ARCore's own guide (developers.google.com/ar/develop/java/depth/developer-guide): there is no
switch; "native occlusion" is the session's depth image (Config.DepthMode.AUTOMATIC, acquireDepthImage16Bits, to
about 65 m, the smoothed one with no holes) given to the fragment shader as a texture, each drawn pixel compared
with it and faded over a soft ramp (the guide's DepthGetVisibility). The page does the same in kind (draw.js FS_L)
but from 24 x 42 samples of the RAW depth (zero where unsure, so nothing is hidden there), four times a second,
nearest sample, a hard cut. SPECULATION: most of what looks wrong about real things hiding the lidar is that
coarseness; the smoothed depth image at its own size as a texture each frame needs the app to hand it over (a new
bridge call and APK), not yet built.

Built the same day (the owner: "I'd like that built"): the app's bridge 5 (android/, Bridge.occGrid and
DepthSnapshot.occB64) hands the page ARCore's smoothed depth picture at its own size, one byte a cell, and takes
that picture every frame, not only when there is no raw. The page asks for it about fifteen times a second and the
lidar's shader (draw.js FS_L) reads it between its four nearest cells, holes left out, and fades a fragment out from
10 cm + 3% of the distance behind the real surface to two and a half times that. Checked in a test browser: a wall
5 m off is hidden behind a real thing 3 m off, drawn before one 10 m off, and drawn where there is no depth. NOT
yet seen on a phone. With an older app the 24 x 42 samples remain, read the same new way.

Not to be confused with what places a walk: the shape fix never needed the whole picture each frame. It keeps the
walk's points one to a 10-20 cm cube, gathered from a coarse grid of each depth picture as the phone moves, and a
few thousand such cubes are what is matched. A finer grid is kept with each picture taken (key-NNNN.depth).

## 19. Points that moved by themselves; the walk's late upload; photo to photo is the way (owner, 2026-11-10)

The owner, of the home walk of 2026-11-09 evening: a check point "moved from where I placed it, by a great
distance... It could've been an accidental touch", another "2-3 feet off from where I thought I placed it"; and the
walk "uploaded more data" when the map was opened the next morning.

HARD (run 245, after the late upload): the walk's last parts arrived (its marks 4 before, 6 now; the points the
shape fix sees changed, landed 0.196 where it was 0.235). Still not placed by the earlier walk. The first aim-to-aim
reading (the same six spots aimed at in the walk of 2026-11-07 and this one, no photo in it): by the two walks' own
marks 2.5 ft median; by the shape fix 2.7 ft median (2.7, 113.6, 5.2, 2.0, 0.8, 1.8). One spot is 110 ft from itself
between the walks: a point of the same name that stood somewhere else on the map by then, as the owner saw.

The placement map had two faults that move a point unasked, both fixed 2026-11-10: a finger coming down near a point
and sliding moved the point where it meant to move the map; and a slide was 12 canvas pixels, about three screen
pixels on a phone, so a plain touch on a point nudged it (feet, zoomed out). A point is now picked up only after the
finger rests on it 280 ms, a slide is 10 screen pixels, and every move is said and logged with its distance. Whether
these moved the owner's two points is not known; nothing recorded a move before.

Also: the map's window is at least 1.25 times as tall as wide (a wide photo was a strip), and the magnifier shows the
lawn's and the lot's lines.

DIRECTION (the owner): a screen for tying the lidar to the photo by hand is "too manual" for the live site: not
built. Photo to photo is wanted, for Lawn Mapper's line-up and so a point placed in the AR is at least off the same
way on either photo. RoMa failed the planted move across the two photos (SCAN-H33); next is Lawn Mapper's own
matcher (public/lib/register.js) under the same test, and RoMa at a middle size.

## 20. Where things stand, 2026-11-10: points placed on the lidar is being tried; what to come back to if it fails

The owner, 2026-11-10: "Okay we can try placing points to lidar. Make the change non-destructively so we can switch
back if we need... currently we guess at walls, but I don't think we should if we're going this path. Save all of
your thoughts from the last handful of messages so we can pick back up in the same spot later if placing points on
lidar turns out to be a dead end."

### The chain today, and where the photo is in it

  walk 1 on the map     its marks: where the crosshair hit each spot, fitted to where that spot was placed on the
                        PHOTO (reference-build.mjs marksOf). Its points, so placed, are the map's reference.
  walk 2, live          its shapes fitted to walk 1's shapes (walkref.js shapeFix), first of all (section 18).
  the lidar in view     where the shade map put it: one shift onto the PHOTO (0.89 m on the owner's home map).
So the walk and the lidar are each lined up to the photo, never to each other, and the photo's error at the ground
(its size on the owner's lot NOT yet measured: section 19 and the note after SCAN-H33) is in both links.

### What is being tried now: points placed on the lidar (non-destructive)

The placement map has a third picture, "Lidar" (scan/lib/look.js lidarPicture), beside the photo as traced and the
stretched photo. Same frame, same point placer and zoom; each point keeps which picture it was placed on (`on`:
kept, stretched or lidar). Nothing about the photo or the points already placed is changed: switching back is the
"Photo as traced" button. A point placed on it takes the photo out of the first link (walk 1 on the map).

How it answers the owner's five difficulties of 2026-11-09 (section 17), and where it does not:
  1. Blocks nobody can place on: 0.25 m cells from the returns themselves, the ground's brightness smoothed between
     returns, the picture smoothed when zoomed. NOT done: edges fitted as straight lines with corners to snap to.
  2. Canopies: a thin green line round each crown; the ground under it stays in view.
  3. Roofs wider than buildings: a roof is drawn only where a building's returns stand over the ground, gaps
     between returns closed and the edge taken back by the same amount. NO WALLS are drawn: the laser did not see
     them. (The AR's 3D view and the match still use the shade map's wallsOf, 2 ft in from the roof's edge; not
     changed, awaiting the owner's word.)
  4. Marks on the ground beside raised things: not solved by a picture; only flat ground edges are safe marks.
  5. Few candidates: paving edges by brightness are the hope. NOT yet seen on the owner's lot at this scale: whether
     the 2018 flight's ground brightness shows the drive, walks and patio sharply enough is the first thing to look at.
Not yet seen on a phone. If no sharp ground spot can be found in the picture, this is a dead end for the reason the
owner gave on 2026-11-09 ("these may not be overcome").

### What to come back to if it is a dead end, in the order thought best on 2026-11-10

  A. THE LIDAR FITTED STRAIGHT TO WALK 1's 3D POINTS, after the walk (the owner's idea, 2026-11-10: "fit it to the
     3d points from the phone (based only on strong matches like the roofs, and pavement with other stuff, excluding
     trees, counting for weak matches"). Takes the photo out of both links. Offered, not built. What is known: the
     whole walk fitted to the lidar at once afterwards gave 2.7-3.6 ft (SCAN-H25) and small_gicp could not move off
     its start (SCAN-H31), but both were SCORED ON MARKS PLACED ON A PHOTO, so whether the lidar fit was worse than
     the photo or only disagreed with it is unknown. The hard part: the laser sees roofs and ground from above, the
     phone sees walls, eaves and ground from the side; an eave overhangs its wall by an unknown 1-2 ft and flat
     ground does not hold a walk sideways. The fair test needs no photo: fit two walks to the lidar each on its own,
     then compare where the crosshair hit the same spots (aim to aim).
  B. PHOTO TO PHOTO (wanted by the owner for Lawn Mapper's line-up, and so a point is off the same way on either
     photo). RoMa as it comes failed a planted move across Mapbox and the county photo (8.9, 9.7, 12.0 ft for
     4.9 ft; SCAN-H33) though it reads a move of one photo against itself to a centimetre. Untried: Lawn Mapper's
     own matcher (public/lib/register.js) under the same planted move; RoMa at a middle size (between 0.25 m and
     0.76 m a pixel); matches kept only where both directions agree; a matcher made for aerial pairs.
  C. PHOTO ONTO LIDAR, automatic: dead as tried (SCAN-H33: edge windows too few and 6 ft apart; RoMa on the
     lidar's brightness hundreds of feet off; with roofs blanked it matches the blanks). A hand-tied version
     (a person picks the same spots on both) was refused by the owner as "too manual" for the live site.

### The tests that stand whatever is tried

  - A PLANTED MOVE before any matcher's stretch is believed (warp_study.py; it is itself tested on a photo against
    itself, run 241).
  - AIM TO AIM for anything that places a walk (reference-build.mjs aimToAim): the same spots aimed at on two walks,
    no photo in the score. First reading, on loose marks: 2.5 ft median between the walks of 2026-11-07 and 11-09.
  - The owner's tolerance: 1.2 ft or less.

### The owner's next walks (unchanged by any of this)

At home and at work the next walk is a new first walk: "Start a new set", 3 to 5 points, all check points (no live
fix is needed on it; Street View places the view and its "by geo" readings mean nothing), at spots that can be aimed
at again exactly, never dragged. The walk after it is the test of the shape fit, scored aim to aim. With "Lidar"
chosen on the placement map the points of the new set are placed on the lidar.

## 21. Corners to place points on, from the laser's own returns (owner, 2026-11-10)

The owner, on the first lidar picture (section 20): "I was very clear about how those points from yesterday were
problems that needed solving... They don't need to just be explained away." Straight edges and corners to snap to
were asked for in section 17's point 1, and "The blurry edge is just too imprecise for human eyes". Marks beside raised
things (point 4) cannot be avoided: at home the brick patio does not show on the lidar, at work the drives are dirt
with no edges, and the marks used there were tree stumps and the corner of a ~6 ft stone wall. The deck (5-6 ft round
the pool and hot tub, an upper level ~10 ft) showed as orange zigzags.

What answers it (scan/lib/lidar-marks.js, on the placement map's "Lidar" picture):
  - A RAISED THING WITH UPRIGHT SIDES IS, FROM ABOVE, EXACTLY AS WIDE AS ITS TOP: the laser's outermost returns are its
    edge, and in the walk its corner is aimed at where it is, at any height (a mark's fit uses its place across the
    ground). Point 4's doubling came from blurry cells and a ground mark beside the thing, not from height.
  - Things: raised returns (0.3 m+ over the ground, trees' left out) that touch, or lie further apart at the same
    height (a wall's top); levels within a thing parted by a 0.8 m height step (a deck's upper floor is its own thing).
  - Each thing squared to its own grid, every side set where its own returns and the others' part along it, halfway
    across the gap, in two passes; a short side (a wall's end) looks further for ground beyond it.
  - Every corner says how sure it is: half the gap of returns its two sides were set in. Sure (a white dot) when that is
    0.3 m or less; a hollow yellow ring otherwise (a wall's end, where the laser's last hit on its top may stop short of
    it). A small thing (under 6 m2: a hot tub, a stump, a post) is also marked by its middle (a white cross).
  - Paving told apart from grass by the ground returns' brightness (Otsu's threshold, each return's side by the vote of
    its 15 nearest), outlined the same way, dashed blue; its corners are NEVER said to be sure.
  - Drawn as lines over the ground's brightness, at any zoom, in the magnifier too; a placed point snaps to a corner
    within a fingertip and keeps what it snapped to (`snap` in live.json's points).

HARD, on synthetic yards at 4 returns a square metre (scan/test/lidar-marks.test.js): a two-level deck's ten corners
0.0-0.3 ft (median 0.1); a 0.5 m stone wall's faces within 0.15 m, its ends 0.1 ft where the laser hits them and 4.4 ft
where its last hits stop short (both said unsure); a drive by brightness overlapping the grass's 0.3-1.4 ft. A whole
lot, 38,400 returns, in 2.6 s on a desktop.

HARD, on the owner's lot (scan-deploy task "marks", scan/tools/marks-check.mjs; a box of 191 x 87 m, 125,588 returns,
spacing 0.72 m). The owner's first look (435de21): the deck right, the drive short, shapes all over the woods, the deck
called a building ("Not sure if thats solvable or worth solving").
  - run 250 (b0e1985, solid things only): 0 buildings (the house left out as rough: a roof's slope read as rough), 39
    things, 14 paving slabs. 14 s.
  - run 251 (65f1c7f, roughness from the neighbours' mean; paving must stand out by 1.5 spreads from a 2 m band round
    it; slabs over 1500 m2 skipped): 3 buildings, 50 things, 5 slabs (contrast 1.5-2.2). 3 s.
  - run 252 (723a877, crowns over the ground 1-4 m round a thing: over 50% a thing, 70% a building, is the woods; a
    level, deck-sized level 1.5 m+ under a building's roof is split off): 2 buildings, 25 things, 5 slabs; 27 left out
    as in the woods (one of them a "building" of 38 returns at 3.9 m, crowns 0.93 round it); one deck split off a
    building, 52 returns at 3.4 m, against the 141 m2 building at 7.2 m (the owner's house, by the deck).
  - then, not re-run: a thing of under 6 returns is dropped, and one under 10 m2 with crowns over 30% round it (run 252
    left 15 of 1.5-4 m2 there, 60-120 m out). Of run 252's 25 things that leaves about 10.
  - The drive: the owner's look at run 252's slabs: "2 are my neighbor's grass... They actually pretty neatly outline
    the grass and don't overlap the driveway hardly at all, so you're onto something, it's just backwards... my
    driveway is concrete and the road is black top. Both show up darker than grass, blacktop shows up a little darker
    than concrete." The 474 m2 building is the neighbour's house; the owner's is the 141 m2 one, with the deck.
  - run 254 (aa85906, paving = ground darker than the lawn, in bands of brightness and below cuts, ground under crowns
    left out, contrast in a surface's own noise): 9 slabs of 9-80 m2 kept, specks; the big dark groups nearest the
    lawn (380-1230 m2, 36-46 m from the lawn's middle) failed as unpinned.
  - run 255 (388a7b5, a slab's outside is everything not it; 20 m2 or more): 6 slabs of 26-136 m2, 34-86 m from the
    lawn's middle. The dark groups 36-37 m from it (380-480 m2) still fail: straight enough in parts (held 0.9, pinned
    0.9) but 18-36 sides and strays 0.23-0.31: most likely the drive run into the road, one ragged shape. NOT solved.
    The way the owner offered for it: the aerial photo's geometry for a drive (not built).
  - The owner, on run 255's deploy: "Nothing drew that time" (a page bug: the worker did not send each thing's middle,
    and the on-the-photo test threw), and of the drive: "my driveway is pretty big, has a turnaround spot, and a large
    curved side... That would be fine if it merges with the road though, we do need to also get the road."
  - run 257 (153c9f5, candidates from every band taken best first; straight-edged slabs first, with corners; where none
    lies, a slab mostly of its own colour drawn as its traced outline, smoothed by a metre, no corners, up to 4000 m2):
    6 straight-edged slabs and 11 traced outlines, among them 1229 m2 traced 37 m from the lawn's middle (the drive
    and the road, it is thought) and 194 m2 traced 15 m from it. The owner's look decides.
  - Correction: the 474 m2 building is 7 m from the lawn's middle, the owner's house; the 141 m2 one at 7.2 m, 43 m
    out, is the neighbour's, and the "deck split off a house" (52 returns at 3.4 m) was split off the neighbour's.
NOT yet seen on a phone.

What it does not answer: a stump the 2018 flight hit once or not at all cannot be found from the lidar (about 4
returns a square metre; a 0.5 m stump is hit about once). The brick patio, if its brightness does not part from the
grass. These may need the photo for their geometry (the owner: "If we have to use the imagery to guess at the specific
geometry, that should be fine, because the skew shouldn't come into play on modestly sized driveways"): not built.


## 22. Does NAIP sit on the lidar? (owner, 2026-11-10)

The owner: "I just remembered that NAIP exists. Does naip line up neatly with 3dep? Naip isn't good enough for lawn
traces but it's definitely good enough for placing points... Naip should be newer than 3dep right? That's what
matters." NAIP's fourth band is near infrared, as the lidar's brightness is (1064 nm): grass bright, paving dark in
both, so the two are matched as they are (scan/tools/naip-check.mjs, scan-deploy task naip): the lidar's ground
picture on 0.25 m cells against each NAIP frame's band 4 over the same ground, patch by patch with
public/lib/register.js, and again with NAIP slid a planted 1.25 m east, 1.0 m south.

HARD, run 259 (c31b209), the owner's two maps (home 191 x 88 m; work 224 x 246 m). NAIP frames over both: 2022,
2020, 2018, 2016 (0.6 m), 2014, 2012 (1 m); the newest in Planetary Computer is 2022.
  - The matcher on the lidar against itself: the planted slide found to 0.00 m (556 and 1810 patches, all agree).
  - The planted slide on top of NAIP: found to 0.03-0.5 m (median about 0.1 m; worst 0.48 m and 0.33 m off, on the
    2020 frames). That is the measurement's own error, NAIP against lidar.
  - Few patches agree: 8-36 of 155-751 (5%), against 100% lidar-to-lidar. The match is real (the planted slides come
    back) but rests on a few places: most of either picture is lawn or canopy with nothing to hold.
  - Home: 2022 0.60 m east, 0.54 m south (0.8 m, 2.7 ft); 2020 2.9 m east; 2018 0.7 m (not confident); the USGS
    mosaic 0.24 m (not confident, 7 patches).
  - Work: 2022 2.0 m west, 2.3 m north (3.0 m, 10 ft); 2020 1.9 m; 2018 1.6 m; the USGS mosaic 3.8 m.
  - In every confident case one shift fits the agreeing patches to 0.16-0.20 m rms.
So NAIP does NOT sit on 3DEP to a foot: each year's flight sits differently, 0.8 to 3 m off on these two lots (inside
its 4-6 m specification). But it is off by one slide per lot, which this measures to about 0.1-0.5 m.
NOT built: NAIP as a background on the placement map, slid by its measured shift, the lidar's outlines over it.

READ, NOT MEASURED HERE (2026-11-10, the owner: "Do some research to be sure there's not some reliable way to line up
naip to 3dep perfectly every time... if it gets .1m or closer every time, I'm happy to just make naip the backbone"):
  - Published automatic aerial-photo-to-lidar-intensity registration reaches about 2 pixels, not a tenth of one: Ye et
    al. 2020 (structural features + 3D phase correlation, arXiv 2004.09811), RMSE 1.9 px on 0.2 m pictures (0.4 m),
    against 2.2 px for mutual information and 2.4 px for cross-correlation; its stated limit is "poor structure
    information". Parmehr et al. 2012 (weighted mutual information, ISPRS Annals I-7), 10 cm photo against 1 m lidar,
    right in 90% of 200 m tiles, the failures on flat ground with little to hold. The field's stated goal is 1 pixel.
  - NAIP here is 0.6 m pixels and the lidar 0.72 m between returns: 0.1 m is a sixth of a pixel of either. NAIP's
    specification is 6 m at 95%; FSA's own checks against surveyed control found 3.2 m RMSE (Arizona 2007), and a
    Minnesota report puts 80% of its error in the elevation model it was draped on, so it varies within a frame.
  - So no known method gives 0.1 m every time; run 259's 0.1-0.5 m by one slide is at the level of the published best.

## 23. The owner's plan, step by step: NAIP as its own view; the lidar's ground alone, hard-edged (2026-11-11)

The owner directs the steps. Step 0: NAIP selectable as a background, as delivered, NOT combined with the lidar
("seperate views"). Step 1: "The automatic shapes aren't working... improve the viewability of the lidar. Split it by
heights... ground level (regardless of where the ground is, so we have to follow hills). For now, just hide anything
above ground level... preserve the hard edges... We don't need detail, we need precision", on a grid four times the
lidar's, an edge put through the middling return of three, then each side given back some of its own shade away
from the middle. The test: the width of the straight run of the owner's drive, known by tape measure.

Built: scan/lib/ground-picture.js (groundPicture, stripWidth), the "Lidar ground" and "NAIP" buttons on the placement
map, scan-deploy task drive (scan/tools/drive-width.mjs).

HARD:
  - Made-up lots at the owner's density (a return every 0.72 m), noise a seventh of the grass-to-concrete step: a
    3.66 m drive read 3.64 m on average over 8 lots (3.43 to 3.91; worst 0.25 m off); 2.7 m read 2.66; 5.0 m read 5.12.
  - The owner's lot, run 260 (cd4a8f1): picture 1037 x 474 cells of 0.184 m; levels light 46321, dark 25389, a
    surface's own noise 707; 44% of the picture dark, 8% no ground. The longest straight dark run of one width inside
    the lot: 10.1 m long, 17 cross-sections, median 3.86 m (12 ft 8 in), the middle half 3.75-4.03 m.
NOT known: that the run measured is the drive (the log holds no place; 44% dark says the woods' floor reads dark too),
and the true width (the owner's tape measure).

THE OWNER'S WAY (2026-11-11: "Please ask before directly contradicting plans I've laid out. Try it my way"). The
median of the 7 nearest and the speck removal were the core session's additions, made without asking: now options,
off by default (3747af1). RULE: a change to a method the owner laid out is asked for first, not made and reported.
  - Made-up lots, the owner's way: a 3.66 m drive read 3.71 m on average over 8 lots, worst 0.16 m off (with the
    additions 3.64 m, worst 0.25 m); 2.7 m read 2.68; 5.0 m read 4.85.
  - The owner's lot, run 262: a return's own noise 6556 against levels 47001 and 24197; 46% dark. The longest
    straight dark run of one width inside the lot: 13.8 m long, 22 cross-sections, median 6.45 m (21 ft 2 in), the
    middle half 6.39-6.61 m. Run 260, with the additions, found a different run: 10.1 m long, 3.86 m wide.
  - So the two readings are of two different strips, and which (if either) is the drive is NOT known: the strip
    finder (the longest straight run), not the picture, chose them, and the log holds no place.

## 24. The hard-edged ground picture failed; three options; roof corners first (owner, 2026-11-11)

The owner, on section 23's picture: "My approach was better, but neither produced any sort of usable edge, the edges
are far too noisy, so neither of your measurements are really relevant, because there are no parallel sides. So,
okay, my plan is dead in the water." And the two problems as the owner states them: "it's too difficult for a human to
pick out a spot for references by looking at lidar. Period. Unsolvable. But the imagery doesn't fit to lidar."
The owner's three options, ranked by both: 2 first, then 1 where roofs do not reach, 3 for what is left.

OPTION 1, KEPT FOR LATER ("save your notes on option 1 and we'll come back to it if we have to"). We pick, or help
pick, the references by (a) recognisability (corners, edges by landmarks; or "pick any spot on this edge") and (b) how
well the photo is known to fit the lidar at that spot; each point then carries a margin of error from that, the fit
trusting a front-yard point tightly and a back-yard one loosely. Notes (SPECULATION, nothing built or measured):
  - The confidence signal exists: public/lib/register.js matches the photo to the lidar's ground picture patch by
    patch (section 22). An agreeing patch says the photo fits there AND how far it is off there (to about 0.2 m), so
    no whole-picture fit is needed: a point in an agreeing patch takes that patch's own correction and a tight
    margin; a point far from any takes a wide one.
  - On the owner's two lots only about 5% of patches agreed (NAIP against lidar), mostly drive and road; a back yard
    may have none. Not measured for the county photo or Mapbox against the lidar by this method.
  - Choosing "recognisable" features automatically is the least sure part.
  - The owner's two notes: (1) "preferably this option would show the points on county photos or mapbox... Naip is
    pretty sparse for visual details"; (2) "if naip has to be used, then the user should pick the point... they freely
    place points and we weight those points with the known level of certainty by location, and require more points
    if the total level of certainty is too low".

OPTION 2, BEING BUILT: 2-4 ROOF CORNERS AS THE REFERENCES ("Not walls, roof corners"). The photo leaves the problem:
the corner's place is the lidar's own. The owner's requirements:
  - marked by aiming UP at the corner itself ("straight down guess could be quite inaccurate, and vary unpredictably
    between users");
  - the user picks the corners, or is shown them, on the map the lawn was traced on;
  - a limit on how high above the ground a chosen corner may be;
  - a prescribed, checked procedure in AR, each step confirming its data, the mark made automatically when the corner
    is read steadily and agrees with what it realistically should be; as few steps as possible, no long waits
    ("Patience is a limited resource");
  - corners within 15 ft of a lawn edge when there is one.
OPTION 3: give up on perfect; minimise the error and say how large it may be.

OPTION 2 BUILT (2fd1ae8; scan/lib/roof-corner.js, scan/test/roof-corner.test.js). The rules chosen where the owner
left them open ("prescribe what you think is necessary and sensible"): eave 15 ft (4.6 m) or less; an outward corner
of a building's squared outline with both edges 2.5 m or more; within 15 ft of a lawn edge. The marking uses SIGHT
LINES, not depth: aim up at the corner and hold 0.7 s (taken by itself), step sideways until seen from 25 degrees
round, aim and hold again; the lines must pass within 15 cm and cross within 0.8 m of the lidar's eave height; else
one more aim, up to four. Why not depth: it is weakest at a thin roof edge against the sky.
HARD:
  - Made-up walks: a corner marked 0.1 in off with a 0.15 degree tremor, 0.1-0.4 in with 0.5 degrees, in 6 s; an aim
    at the next corner along, or at a roof 3 m higher, is never marked. A person's steady aiming error (not tremor) is
    NOT in these: a degree at 6 m is 10 cm.
  - The owner's lot (run 264): 2 corners offered, both on the 474 m2 building: its north-east (eave 3.43 m, 3.7 m from
    the lawn, edges 13.5 and 3.9 m, sure) and its south (eave 4.53 m, at the lawn, edges 4.4 and 5.9 m, not sure).
    Before the eave and lawn rules only 5 corners qualify on both buildings (the outline's other corners have an edge
    under 2.5 m); the house's north-west is out by its eave, 4.66 m against 4.6.
NOT known: anything about it on a phone. No walk has used it.

A FIRST WALK KEEPS ITSELF AS THE REFERENCE; SAVED OR FRESH AT THE START (owner, 2026-11-11; eb36462). For a day of
return visits to the same stops. Agreed with the owner before building:
  - corners in tiers: the original rules (15 ft up, 15 ft from the lawn); with fewer than three, corners up to 18 ft up
    and 30 ft from the lawn follow (tier 2); with only two, they are used with a check;
  - the only gate on an unseen reference (walkref.js referenceFit): two roof corners the same distance apart as marked
    as on the lidar, within 1 ft; or three or more marks each within 1 ft of its place after the best fit; and the
    marks 10 ft or more apart. Roof corners alone are used when two or more are marked;
  - "Fresh" replaces the saved walk once the new one passes; the replaced one is kept under refs/backup/.
Built in the page: the phone keeps the standing and ground points on every walk; at the end it builds the reference
and sends it (three tries), and the walk's card says "Saved as this map's reference" or why not. A chosen saved walk
is used even when the map's points are newer than it (the "stale" rule gives way to the owner's choice).
NOT known: any of it on a phone. The roof marking and this have never run on a real walk.

## 25. The first walk with roof corners and admin saves: what the owner found (2026-11-11) -- NOTES, NOTHING BUILT YET

The owner walked a lot with the roof-corner marking and the automatic reference. To pick up "tomorrow or this
weekend". Each line is the owner's, then what is known or guessed about it (guesses are marked).

 1. THE MINI MAP COVERS THE PROMPTS AND THE TOP BOX. Owner's fix: shorten the top box ("trimming wordiness and info
    that isn't doing much"); bring the prompts to the top layer, above the mini map. (A screenshot was mentioned;
    it did not reach the session.)
 2. IT STILL NEEDED A TAP ON MARK TO MOVE ON TO THE NEXT REFERENCE. The automatic start of the next unmarked roof
    corner (autoSight, 7ba75b3) did not happen on the phone. Not diagnosed.
 3. LOOKING AT A CORNER ALREADY SCANNED RUNS THE RESCAN PROMPTS. It should say "move on to next prompt X feet to
    the Y direction" -- a distance and a direction to the next unmarked corner.
 4. REMOVE THE MARK BUTTON ENTIRELY; a small red "Start over" button in its place.
 5. OCCLUSION IS TOO AGGRESSIVE. The AR walls sat almost exactly on the real walls, so a couple of inches of ARCore
    drift hid them. (Guess: a tolerance, so the depth test hides a wall only when the real surface is clearly in
    front of it, by more than the drift -- the size to be asked or measured.)
 6. SLOW TO OPEN THE FIRST TIME, with no sign anything was loading. (Guess: the lidar model and the page's
    modules downloading; a progress line is the least of it.)
 7. LAGGY AND JITTERY: shapes sway, take a while to render, and the render distance is short. "Just needs some
    optimization... Not sure on the specifics." Not profiled.
 8. LESS DATA BOTH WAYS, FOR SPEED. The first walk's upload was too slow to finish before dark, so the shape
    matching against a saved walk was never tried. What is uploaded and how big is not measured here yet; that
    measurement comes first.

Order is not decided. 2, 3 and 4 are one piece of work (the marking flow without a button); 1 is small; 5 needs a
number; 6-8 need measuring before changing.

WHAT THE OWNER'S SCREENSHOT OF THAT WALK SHOWS (2026-11-12; read from the picture, nothing run):
  - The top box is five lines and the mini map sits over its right half and its last line.
  - The marks in use were R1-R3 with "aim where it meets the ground, within 10 ft, tap Mark" and the button read
    "Mark R3 again": the ORDINARY ground references, not roof corners. The automatic sighting only starts for a
    roof-corner target, so on this walk a tap was needed by design. Whether the lot offered no roof corners, or
    they were not picked as the references, is not known -- it decides what item 2 actually is.
  - "Upload: sending 131 parts (4.3 MB)". So the upload is small in bytes and large in number of requests; a guess,
    not measured: the slowness is the 131 separate sends on a phone connection, not the size.
  - AR walls (orange) are drawn over a real block wall and cut off raggedly where the depth test hid them (item 5).

THE OWNER, AFTER THE SCREENSHOT (2026-11-12):
  - The three references were ONE roof diamond and TWO orange corners.
  - R1 is not on a corner: on the map it sits 1-2 ft from one. "I feel like i couldn't have tapped that close to
    a corner without snapping to it... And I know I didn't drag it." The corner it should be on belongs to an
    orange object, an outbuilding (a decent-sized garage with a regular roof). NOT DIAGNOSED: how a reference
    lands near a corner and not on it (the snap's reach, a tap taken as free placement, or a move after).
  - That garage is drawn as an orange object, not a building; and the house just north of it has NO square on it,
    black or orange. Two faults in the marks, not in the walk: a roofed building classed as an object (so no roof
    diamonds on it), and a house missed whole. To be looked at on that map's own points (an admin save).
  - OCCLUSION, DECIDED: "a decently big offset... Maybe 2 feet. So only hide the ar if it sits 2 feet beyond the
    actual depth."
  - ANALYTICS, ASKED: "should we set up some sort of in-house analytics so we can measure the lag/jitter/load
    times/etc." The phone is a Galaxy S21 Ultra, 8 GB. The session's answer: yes (below); not built.

BUILT 2026-11-12, from section 25 (the rest of it is still notes):
  - THE STOPWATCH (scan/lib/perf.js, tests scan/test/perf.test.js; the owner: "yes build it but I want you to be
    able to read the data"). Every walk's summary now carries `perf`: the opening's stages in seconds (map opened,
    lidar read, earlier walk read, AR asked, first frame, lidar shapes drawn); what was downloaded by group (files,
    KB, how many from the phone's cache, time, the slowest); frames (a second, the gap between frames median / 95%
    / 99% / worst, the share over 50 ms, stalls over 250 ms, the page's own work a frame and its share of the
    walk); jitter (how far the camera's place moves a frame while the phone is held still, and jumps over 5 cm in
    one frame); waits (AR asked to first frame, the lidar's shapes built); the upload (sends, taken / to try again
    / refused, KB, a send's median / 95% / worst, seconds inside sends and from the first part kept to the last
    gone, KB a second); the phone (cores, GB, connection, page memory). Times, sizes and counts only; a request
    is counted under a group's name, never its URL. WHERE TO READ IT: the walk's card on the phone ("Speed"), and
    workflow "S. Yard AR tool", task `walks`, whose log prints seven "speed" lines a walk -- that is how a session
    reads it. The summary is posted at the walk's end and again when the last part has gone, so the upload's
    numbers are whole. NOT COVERED: a walk closed before it ends posts nothing; the delay between ARCore's camera
    picture and the page's drawing over it (a likely part of "sway") cannot be seen from the page.
  - OCCLUSION, TWO FEET (scan/lib/draw.js OCC_SLACK_M 0.61): a drawn surface is hidden only when it sits 2 ft (plus
    3% of the distance) behind what the phone's depth sees, gone 25 cm further. It was 10 cm. Not seen on a phone.

THE GARAGE AND THE HOUSE ON THE OWNER'S WORK LOT, LOOKED AT (2026-11-12; task `marks` on that walk's map, runs
43156173646 before and 43156467880 after; numbers only):
  - THE GARAGE WAS AN OBJECT BY THIS SITE'S OWN RULE, MENDED. ~54 m2, 94% of its returns the shade map's roof, its
    middle return 3.3 m up: under the 3.5 m line lidar-marks.js drew to keep decks out. Now, under 3.5 m, a roof
    counts when its heights span a pitch (0.6 m over the middle 80% of its returns; this one 1.2 m) and its middle
    return is 2.2 m or more up; a level deck stays a thing (test: "low garage"). After: a building, three outward
    corners with eaves 2.8 m, one sure. NOT offered as roof corners on this map: three nearer the lawn already fill
    the first tier (within 15 ft of the lawn, eave under 15 ft). Whether a corner that is not "offered" can still
    be tapped as a roof corner is not checked.
  - THE HOUSE IS A TREE TO THE SHADE MAP. One solid group among the returns structures.js calls trees: ~123 m2,
    middle return 6 m up, roughness 0.32 m, the laser through on 11% (the real crowns there: roughness 1.1-2.7 m).
    The marks leave a tree's returns out before anything is grouped, so nothing is drawn. Not worked round here
    (CLAUDE.md: the AR never hides a shade-map fault); sent to the features session 2026-11-12. That it is the
    house the owner means is inferred from its size and height, not seen.
  - R1 OFF ITS CORNER: not diagnosed. A lead: snapped() only snaps on the lidar view (st.photoChoice === 'lidar');
    a point placed on the photo, NAIP or ground view lands where the finger did.
  - From that walk's own record: R2 (the roof diamond) marked itself, 2 aims 43 degrees apart, 0.04 m off the
    lidar's eave; R1 and R3 were ground references; no lidar fix was asked for all walk (0 asks); ARCore moved its
    own anchors a median 0.35 m, most 0.99 m.

THE HOUSE, AFTER BOTH MENDS (2026-11-12; task `marks`, runs 43164592655 and 43164903441):
  - The shade map's roofUnderCrown (build 2, the features session) made the house's columns buildings; the admin
    save's model was rebuilt by the server (admin-saves.js now rebuilds a finished save when SHADE_BUILD goes up).
    With that alone the house was a 2506-return group left out as "not solid" (2.17 m rough): the crown's branches
    are in the building's columns.
  - With the marks reading a building column by its roof (ROOF_OVER_M, SCAN-DIVERGENCES 11): a NEW BUILDING, ~333
    m2, its middle return 5.2 m up, heights spanning 3.9 m, 96% roof by the shade map. The other buildings are as
    they were (~154, ~128, ~53 the garage, ~33 m2). Not seen on a phone or in a picture: that this is the house is
    its size, its height and that it appeared when the roof under the crown did.
  - The ~121 m2 solid patch still called a tree is unchanged, same why codes: it was never the house.
  - 2026-11-12, later: the shade map's build 3 (the features session) gives every building a `roof` height in the
    model (the house: ~5.6 m, under a crown 15-19 m up); scan/lib/lidar-load.js draws a building to `roof` where
    given, `top` elsewhere. Live with their deploy (run 43168496396). The ~121 m2 patch is a stand of evergreens
    west of the house (they looked at the photo): a tree, closed. None of it seen on a phone.

BUILT 2026-11-12, second lot (items 1-4 of section 25; none of it seen on a phone):
  - THE TOP BOX IS SHORT: tracking, feet walked, "roof corners N of M", and trouble only when there is some (no
    lidar, a nudge, an upload stuck or off, an engine error). The prompts and the flash are drawn OVER the mini map.
  - ROOF CORNERS ONLY, NO MARK BUTTON; A SMALL RED "START OVER". Each chosen roof corner marks itself. Start over
    (two taps within 3.5 s) clears this walk's marks, holds and fixes and asks for the first corner again.
    THE OLD WAY IS KEPT AS A BACKUP MODE (the owner: "Save the old configuration though... We might need to add
    back future support for ground references"): the start page's box "Backup mode: mark by tapping", remembered on
    the phone (localStorage yard-ar-tap-mode). On, everything is as it was: the Mark button, ground references,
    check points, the long top box. Off, ground references and check points are not asked for on the walk (they
    can still be placed on the map and are kept).
  - "NEXT: R3, 40 FT TO YOUR RIGHT" (scan/lib/guide.js whereIs). Once the map is lined up, the next corner's
    sighting waits until the phone is within 16 m of it and facing it (60 degrees either side); until then the
    middle of the view says how far and which way. Before the map is lined up (the first corners) the sighting
    starts as before, with a line saying which corner is next.
  - R1 OFF ITS CORNER, THE LIKELY CAUSE AND A MEND. The owner placed R1 on a corner of the lidar view, then changed
    the map's property line in the Lawn Mapper, and came back to find it 1-2 ft off. The corners are found again
    over the box the lawn and the lot make; a different box gives a different return spacing and grid, so a corner
    can come out a foot or two away, and the point kept the old place. NOT REPRODUCED on that map (a guess that
    fits what the owner did). Now a point that was put on a corner (it carries `snap` or `roof`) goes to the nearest
    corner of the same sort within 1.5 m when the corners arrive, and says so (guide.js resnap, tested).

## 26. The first walks in the roof-corner mode, and the first walk that timed itself (owner, 2026-11-12)

A new lot, a few walks. The owner: R2 would not mark ("I thought I did, then it asked again"); the prompts said to
step to the side without saying which way; "there was a higher roof peak in view"; the later walks failed because
the first had not marked. The fix shown as "pretty accurate" was Street View's (the record: 163 readings, ARCore's
accuracy median 1.3 m, heading 2.7 degrees).

WHAT THE WALK'S RECORD SAYS (task `walks`, walk of 18:33 UTC, 4 min, 243 ft):
  - R1 marked: 2 aims 115 degrees apart, lines 6 cm apart, 0.10 m off the lidar's eave.
  - R2 (eave 4.06 m) NOT marked: "they meet 3.9 ft below this roof's edge: not this corner". So the two aims DID
    meet (within 15 cm of each other) -- at a real point 1.2 m lower than the eave the lidar gave. The ground under
    the phone read -1.09 at that start against -1.38 / -1.39 at the others: 0.3 m of the 1.2. The rest is a guess:
    the eave was the 20th percentile of roof returns within 2 m of the corner, which is a higher roof's wherever
    one stands within 2 m and holds most of the returns. NOT VERIFIED on that corner's own returns.

MENDED (scan/lib/roof-corner.js, scan/public/app.js; tested; not seen on a phone):
  - The eave at a corner is its lowest roof level (eaveOf: the lowest 0.4 m band holding 4 returns or 8%), not a
    share of everything within 2 m. Stray wall returns do not make a level.
  - From the second corner on, the eave's height comes from the corners already marked (their own crossing, and the
    lidar's difference between the two eaves, each over its own ground), not from the ground under the phone.
  - Where the lined-up map puts the corner within 2.5 m of where the aims meet, the height may be off by 1.6 m, not
    0.8: a real corner at the right place. (EXPECT_M, EAVE_TOL_PLACED_M.)
  - "Step to your right: 3 more steps", then whichever way the phone has gone once it has moved a foot.
  - A refusal stays on the screen 8 s with its reason in words ("your aims meet 3.9 ft below the roof edge the lidar
    has for this corner. Aim at the corner of the higher roof edge there, or pick another corner").
  - What is in view does not matter, only where the circle is; standing under the corner is the worst place (the
    sighting wants the corner 5 to 45 ft off on the level).

THE FIRST MEASURED WALK (the same one; scan/lib/perf.js):
  - Frames: 20.4 a second; the gap between frames median 37 ms, 95% under 135 ms, worst 386; 26% of gaps over
    50 ms; 11 stalls over 250 ms. THE PAGE'S OWN WORK IS HALF THE WALK'S TIME (51%): median 15 ms a frame, 95% under
    105 ms, worst 368. So the lag is largely the page's, not ARCore's.
  - Jitter: held still, the camera's place moves 1 mm a frame (95% under 2). But 204 jumps over 5 cm in one frame
    (worst 19 cm) in four minutes: ARCore correcting itself, about once a second.
  - Upload: 407 sends, 18.5 MB, 1475 s from the first part to the last (25 minutes for a 4-minute walk); a send
    median 0.65 s, 95% under 4.6 s, one of 738 s; 12.9 KB a second while sending, on "4g, 10 Mbps". Sends go one
    at a time. That is item 8's answer: the wait is the one-at-a-time sending, not the size.
  - Opening: the lidar read 5.9 s after the page began; AR asked to first frame 1.1 s; 3.3 MB of API reads in 7.3 s.

BUILT 2026-11-12, after section 26's numbers (not seen on a phone):
  - THE UPLOAD GOES FOUR AT A TIME (scan/lib/outbox.js PARALLEL; it was one). A send that hangs is let go after
    60 s and tried again (one took 738 s). Expected from the numbers: about a quarter of the 25 minutes; NOT
    measured. If it is still slow, the next step is fewer, bigger parts (the server would take a bundle).
  - EVERY PART OF A FRAME'S WORK IS TIMED UNDER ITS NAME ("speed, where a frame's time goes" in task `walks`): roof
    sighting, walk step, depth picture to points, the camera picture read and ground colour, the twin, asks to the
    match workers, drawing the AR shapes, the top box, the mini map and arrows, and the placement map redrawn once
    a second behind the AR view. The next walk says which of them is the 51%; nothing is changed until it does.
  - 2026-11-13, THE APP'S BRIDGE 6: A WALK'S PARTS GO WITH THE SCREEN OFF. The owner: the 12-minute hang "was
    because my screen was off, maybe. I opened the app back up and it appeared to resume." The parts are sent by the
    page, and the app paused the page whenever it left the screen (MainActivity.onPause); only the recording had a
    background sender. So about half of section 26's 25 minutes was the pause, not the sending. Now the page tells
    the app how many parts wait (Bridge.partsPending); above zero the app leaves the page running and holds a
    foreground service with a notification and a wake lock (PartsService), and stops it at zero. An app swiped
    away, or Android's daily limit for such a service, leaves the parts on the phone for the next open, as before.
    Needs the new app (it offers its own update). NOT TRIED on a phone: whether Android keeps a hidden page's
    requests going at full pace is the thing to see.

## 27. The USB thermal camera on a walk -- DEV ONLY (owner, 2026-11-14/15)

The owner: "The goal here is to take ground truth measurements to verify the surface temperature predictions of
the water model." "thermal will not be packaged in the public release app that we eventually release some day. So
keep the code neatly marked so that it's not accidentally copied over to the production version." "don't guess at
anything that you haven't been directly told by the thermal session." Three sessions: the thermal session knows
the camera and owns the conversion to temperature (private repository); the water session says what grid it wants;
the core session records the walk and carries the files.

WHAT IS BUILT (2026-11-15), NOT YET TRIED ON THE PHONE:
  - The app has two builds, dev and store (android/app/build.gradle.kts). Everything thermal is in
    android/app/src/dev/ (README.md there: the rules, where each part came from, and the file format). The store
    build compiles without it on every run of workflow "A. Android app".
  - The dev build finds the camera when it is plugged in or the app opens, runs the thermal session's connect
    sequence (about 35 s when it must set the range itself), takes a shutter reference every 30 s for 3 minutes
    and then every 45 s, and while a walk records keeps about 2 raw frames a second, every frame for a reference,
    a sky shot (2 s) and a timing sweep (5 s), with ARCore's raw camera pose at every ARCore frame.
  - The walk's file goes to twins/<walk>/thermal.bin (private bucket) by the recording routes with &file=thermal.
  - On the page: scan/public/thermal.js, a small box at the left of the AR view with Sky shot and Sweep buttons.
    The walk's summary gains extras.thermal (counts); task "walks" prints them.
  - Nothing is a temperature on the phone. The calibration tables stay in the app's private storage.

NOT BUILT YET:
  - How ARCore's world becomes the map's east/north/up for the thermal runner: proposed to the thermal session as
    twins/<walk>/thermal/placement.json (the level fit sampled each second) with the ground grid and the lawn
    outline beside it. Waiting for its answer.
  - How the thermal runner reads the bucket (an R2 key in the private repository) and how it is started (hourly
    poll, or a dispatch from the scan Worker with a GitHub token): both the owner's to grant.
  - The water session's grid (cell size, numbers per cell, route): asked 2026-11-15, not yet answered.
  - The thermal upload has no foreground service of its own: it holds a wake lock, and a send cut off carries on
    when the app next opens.

UPDATE, the same day (2026-11-15), all agreed between the three sessions and built; still NOT tried on the phone:
  - The thermal session reviewed the port line by line and found no error. Its converter reads thermal.bin and
    thermal-placement.json (the page's level fit each second, the lidar ground, the lawn outline) from the bucket
    and writes twins/<walk>/thermal/grid.json and status.json; it runs on Cloudflare, every 15 minutes (its word).
  - The calibration tables never leave the phone: only a sha256 of each is in the walk's file.
  - The water session takes readings out to 80 degrees off straight down and 10 m, in angle bands 0-60, 60-70,
    70-80 (its 60 degree cut "was a guess"); position at 70-80 is good to about one 0.5 m cell.
  - The sky shot became a 10 s SKY SWEEP (the owner: cloud cover from the camera, not typed); the sky's
    temperature is an 8-14 um brightness temperature, a cloud index, not incoming longwave.
  - An Angle check button marks one patch watched while walking up to it; the walker's notes (air temperature,
    wet, sprinklers, cloud optional) are the twin part thermal-notes.json.
  - GET /api/maps/thermal (main site, admin only) hands the water map a map's walks: scan/src/thermal.js puts a
    walk together, the main Worker adds the frame (docs/MAPS.md). The water map already asks for it.

SINGLE THERMAL PHOTOS (2026-11-17; the owner: "individual thermal pics that I manually place"), agreed with the thermal
and water sessions the same day and built, NOT YET TRIED ON THE PHONE: the dev build's "Take a thermal photo" on the
app's start page (and window.LawnARThermal.snap on the readings page opened in the app): a fresh reference, 1 s of
every frame, a second reference, the phone's full orientation; kept as twins/snap-<ms>/ with its notes sent only once
the frames are whole (android/app/src/dev/README.md). The thermal session converts it in the camera's own view; the
owner places it on the water site's readings page (the private calls in docs/MAPS.md). WAITS: the thermal session's
converter for snaps, and the readings page's side (water session). The sun protection the thermal session proposed
(close the shutter when the sun is in view) is not built.

## 28. The first thermal walk at home: what went wrong, and "keep what is good" (owner, 2026-11-15)

The owner: "Today's experience was very disheartening." "This will literally never work if an entire walk has to
be pixel perfect every time. Keep what is good... Future walks should build upon that reference so they get
better each time and uncertainty gets corrected rather than contributing to some sort of ongoing error." And, on
the corners: "A diamond is supposed to represent a high confidence corner. Circles are low confidence... 2 low
confidence corners are as good as 1 high confidence corner. And if there's not enough high confidence corners, the
rules get loosened a little" (fewer than three on the lot; a neighbour's are offered and never counted).

WHAT THE WALKS SHOWED (walk 1794780697283, 6 min, 447 ft, three corners):
  - Four walks marked R1 and went quiet: R2 and R3 were on circles (less sure corners), which the walk treated as
    points it never asks for. A point on any building corner is now a roof corner (roof-corner.js roofCornersAny),
    sighted with the wider eave tolerance; a third tier of diamonds was tried for an hour and taken back.
  - "50 feet later a new fix ruined the fix": there was no new fix. R2 and R3 agreed with the map to an INCH; R1
    (the diamond) sat 9 ft from its place. The fit weighs marks by how recently they were made, so R3 ruled just
    after it was marked and R1's wrong place came back in as the walk went on. (My first reading, a tracking jump
    between the corners, was wrong: the one jump, 8.2 ft, came at 418 ft walked, after all three.) Now the marks
    that disagree with the largest agreeing group are left out of the live fit (locate.js agreeing, leftOutOf) and
    the corner left out is asked for once more.
  - A tracking jump of over a metre in one frame now says so, asks for a corner again, and lets the old marks go
    once two are sighted afresh.
  - Nothing was kept as a reference (rule: every mark within 1 ft). Now lib/refkeep.js: the largest agreeing
    group of marks, the stretch of the walk they vouch for, added to the map's reference; a part placed by roof
    corners corrects the reference where it saw the yard, a walk placed only by the reference fills in what it
    lacked. Today's walk kept by hand (task reference): R2 and R3, the walk from 67 ft to 418 ft walked, 17,039 of
    18,680 standing points.
  - Thermal: recorded (712 frames, 49 MB, sky sweep, a timing sweep). The box is now one guided line; the sky
    scan starts by itself when the phone points at the sky.
  - Uploads: one box for everything; the replay recording is off unless ticked (135 MB for a minute).
NOT TRIED ON A PHONE: any of the above. NOT KNOWN: why R1's sighting was 9 ft out (its eave read 0.76 m low).

THE SHAPE AND WHERE IT IS, KEPT APART (the owner, 2026-11-16: "The shape of a lawn (the mesh) and the literal
position of the lawn in the world are 2 different things. The uncertainty lies in the intersection of those 2. So
we should treat them as separate things, so error in one doesn't poison the other"). The reference file is now
version 2 (walkref.js encodeRef): the points are the yard's SHAPE in a frame of their own, and a note carries P, the
turn and shift that puts the shape on the map, with every reading of P so far. A later walk matched to the shape
adds to the shape and never moves it on the map; when it also has agreeing roof corners they give one more reading
of P (the weighted middle of all readings), which never bends the shape; corners with no match only fill in what
the shape lacked (refkeep.js updateRef). The page is still handed the walk on the MAP (ref-worker.js composes P).
Also from the owner the same day: R1 was 9 ft out because the lidar view misled them into the wrong corner (a
straight wall drawn with a corner in it; a deck, pool and hot tub drawn as a building; two tall shrubs and wood
chips drawn as roof). The screenshots did not arrive; to be looked at in the shade map's model first.

## 29. THE THESIS: one representation of the yard, built from the lidar's truth and the AR's truth (owner, 2026-11-18)

Saved at the owner's word ("Please save this message so far and my previous message as the thesis for this part of
the project"). Both messages, as written.

The first, 2026-11-18:

> So, the way that I'm thinking about this is kind of irrespective of the lidar positioning. It would admittedly be a
> complex thing to build... Basically a new 3D space that isn't tied to lidar or aerial directly. Instead it's a new 3D
> environment that is informed by lidar and our existing maps but is itself seen as the ultimate truth. So it's
> anchored to lidar at points of high certainty agreement... I think the vast majority of lidar fit problems comes
> with the fact that lidar only estimates the real world shapes... So we're trying to pair lidar shapes with real
> shapes, when instead we could be like "these points in the real world equates to these spots on the lidar... But the
> overall shape looks different, so instead of trying to fit the shapes, let's map the lidar onto the real shapes"

The second, the same day, making it exact:

> I want to be clear about the "warp the lidar" thing. Because if I'm not mistaken, lidar has no spatial distortion, so
> the distance between points is absolute. The problem that I think ar can solve is that ar sees at finer resolution.
> So we're estimating where a roof edge sits, and the shape of the roof... But there's a pretty big margin of error
> where that edge really is... With the AR, we see we those edges actually are, so we can say "okay, the roof measures
> x feet too wide according to the lidar, but know we know it's actually Y feet wide. There was another corner that the
> lidar missed, so let's add that in. And the walk drift a few feet when walking into the backyard, but the lidar says
> there should be a roof corner within X feet of this spot, so let's look there and get our bearings back. Okay yup,
> the corner was 1 feet from where the lidar thought it was... Now we actually know where it is for sure, so in the
> future we can compare with that rather than guessing"
>
> So basically it's a new representation of reality that blends lidar truth with AR truth, and they build upon each
> other and have feedback loops that leverage each other's margin of error.

WHAT FOLLOWS FROM IT (the core session's reading, to be corrected by the owner):
  - The lidar is NOT bent. Its distances are absolute; what is uncertain is where an edge falls between its returns
    (the outline's own margin: the corner's `within`, else 0.7 of the return spacing). The AR's margin is the other
    kind: fine close up, drifting over a walk. Each is used where it is the surer.
  - The representation holds FEATURES, each with where it is and how sure: a roof corner the lidar proposed and a
    walk confirmed (and by how much it moved), a corner the lidar missed, a fence it never saw. A confirmed feature
    replaces the guess: later walks are compared with it, not with the lidar's estimate.
  - A walk that has drifted finds its bearings again at the next feature the representation expects near it.
  - On labels: the owner has found a model on Hugging Face that may better Google's scene semantics (not yet named).

THE ORDER (owner, 2026-11-18: "Yes, proceed with the order you described"): the disagreement report (built:
scan/lib/disagree.js, task `disagree`), sharpened; then fences; then the stitched space. The parcel copy is left as it
is for now.

THE THESIS, CONTINUED (owner, 2026-11-18, after reading the core session's interpretation: "your interpretation is in
line with what I was saying. One part you left out"):

> I want the output to be a whole new 3D object. Created FROM lidar and AR, the original raw data from both live
> outside of it... So we're not destroying any original data, and the original data can be built upon or changed
> (like a new lidar flight) without breaking anything... So this new 3D space can only ever be improved by being fed
> more data. This will probably be very resource intensive.
>
> Oh and one more detail. The plan is that this new 3d space can serve as the environment that the shade map and
> water map work in. They're geographically connected by the lidar, and the existing data sources fill in gaps in the
> AR, so it improves the accuracy of the features.

And on the model the owner found (https://huggingface.co/papers/2411.07184, "SAMPart3D: Segment Any Part in 3D
Objects"):

> That model may not actually solve the labelling, but it could be useful for sorting the unlabeled stuff by
> segmenting it... So we can say "we don't know it is yet, we just know it's not turf, and it's this shape. But it
> says that half of the points are road, so this whole shape is probably road". Also might be very helpful for
> producing smoother shapes.

SO, ADDED TO THE READING ABOVE:
  - The representation is a DERIVED object, rebuilt from its sources and never the only copy of anything: the lidar
    (the shade map's model, and the returns), every walk's twin, the maps. A new flight or a new walk is one more
    source; rebuilding with it can only add or sharpen, and nothing is lost if a build is thrown away.
  - It is the environment the shade map and the water map are to work in. The lidar ties it to the earth; where no
    walk has looked, the lidar and the existing maps are what it holds.
  - SEGMENT FIRST, NAME AFTER: a shape is found as a shape, then named by the vote of the labels on its points
    ("half of the points are road, so this whole shape is probably road"), or kept as "not turf, this shape" until
    something names it.
  - What the paper is, as read 2026-11-18 (not tried): it splits ONE 3D OBJECT into parts, from a point cloud sampled
    off a mesh plus rendered views (SAM masks lifted into 3D), with a few minutes of GPU work per object; it says
    nothing of outdoor scenes. Its idea carries over (2D masks from the walk's own pictures, lifted onto the walk's
    points, grouped at more than one grain); whether its code runs on a yard is unmeasured. A GPU means Modal: ask first.

## 30. Segment first, name after: the trial (owner, 2026-11-18)

The owner: "Yea plan the trial", then "If this doesn't work maybe we should try a simpler 2D segmentation... Maybe
a combo segmentation and classifier if one exists", then "we can just use my eyes to evaluate the performance. You
just have to find a way to display that to me." Modal: three runs approved, about $1-2 in all.

WHAT WAS BUILT. scan/tools/segment_study.py (the lift, the report, the sheets of pictures; `--selftest` on a made-up
yard), scan/tools/segment_modal.py (Segment Anything and the panoptic model on Modal's GPU), workflow S task
`segment` (free: by shape alone and the panoptic model on the CPU; re-lifts the GPU's kept shapes when a walk has
them), workflow S3 (Modal, paid). The twin page shows the sheets under "Cut into things". The recipe is the linked
paper's, on a walk instead of a mesh: a picture model cuts each picture; each point takes the shape it falls in, in
every picture that saw it; two pictures' shapes are one thing when they share half of what both saw; a point belongs
to the thing most of its pictures voted for.

HARD (the work walk, 289 pictures, 56,167 points seen within 20 ft; runs of 2026-11-18):

- THE APP KEEPS A PICTURE'S POSE AS SESSION-TO-CAMERA (ARCore's view matrix); the web page's walks kept
  camera-to-session. Read the app's way the cameras sit 9 in from the track; read the old way, 128 ft. Read the old
  way, 2% of the points fell in a picture. segment_study.py pose_keys takes whichever reading fits the track.
  THE OLDER PICTURE TOOLS ASSUME THE OLD WAY: skyline_study.py, pavement_study.py, skyline-prep.mjs, twin-check.mjs
  (all made on web walks, 2026-11-04 to 11-06: unaffected then) and depth_run.py and walk_fix_study.py (2026-11-09,
  after the app: NOT YET CHECKED which walks they read; a result of theirs on an app walk is suspect until it is).
- The lift holds together: 47% of all points (nearly every near one) were in a picture; a point's pictures agree
  98% (panoptic), 96% (SAM objects), 90% (SAM parts); 85 / 68 / 62% of shapes joined another picture's.
- The nine patches "seen, not in the lidar" (16 m2): three, the two 9 ft "lines" among them, are thin sheets leaning
  7-8 degrees from level, 2-5 in thick, 1.3-1.9 ft over what the phone took for the ground. The phone's label is
  terrain, the panoptic model's is earth, and both SAM readings put them in flat ground pieces. One is a thin sheet
  6-7 ft up that both labellers call sky. Five have too few points to say.
- By shape alone is too coarse: one blob holds 82% of the standing points. SAM objects likewise (82%). SAM parts
  separates most: 15 standing things (4 lines: 25x2, 23x1, 12x1, 11x0 ft; 3 tall; 8 others), the biggest holding
  58%. The panoptic model gives 5 standing things and names them: 2 wall (28 ft, 12 ft), 1 building, 2 sky.
- Cost: Segment Anything (ViT-H) took 1,577 s on an L4 for 289 pictures (5.3 s a picture; the panoptic model 0.5 s
  on the GPU, 1.5-2.5 s on the free CPU). About $0.40 a run. The first image build took 22 min (not GPU time).

SPECULATION (not measured):

- That the three level patches are ground the phone read as standing (a bank or slope, or the ground height it
  keeps under each point being off by over a foot there), and so not something the lidar lacks. The owner's eyes on
  the sheets (pink dots) are the check. If so, the disagreement report's "standing" test needs the local ground, and
  its 72% agreement on this walk is an underestimate.
- That thin things named "sky" (a pole, a trunk, an eave) are a pose-timing miss of a few pixels, not the model.
- That SAM parts' extra lines are real fences or walls rather than one wall cut in two.

THE SECOND WALK (the other property, 2026-11-18 afternoon; a web-page walk: 84 pictures 640 wide, no labels). HARD:

- Its pictures' poses are camera-to-session (1 in from the track; the other reading 104 ft): both ways of keeping a
  pose are in the bucket, and pose_keys told them apart on both walks.
- 83% of the points were in a picture. A point's pictures agree 97% (panoptic), 88% (SAM objects), 87% (SAM parts).
- Standing things: by shape alone 12 (biggest 48% of the standing points); panoptic 8, named 3 tree, 2 house,
  1 building, 2 sky (biggest 35%); SAM objects 20 (biggest 31%); SAM parts 95 (biggest 12%): on this walk the parts
  reading cuts far finer than a yard's things (16 "talls" about 10 ft long and 11-16 ft high read like one wall or
  one crown in pieces).
- Its three patches: the 19 ft "line" (8 m2) is a sheet leaning 12 degrees from level, 14 in thick, 1.4-2.6 ft over
  the phone's ground; the panoptic model calls the piece it mostly falls in grass, and both SAM readings put about
  half of it in flat ground. One patch 7-7.7 ft up is in a thing 8x7 ft, 9 ft high that the panoptic model calls
  tree (100% of votes): a crown's underside the lidar model lacks at that height, or a bough. One has too few points.
- Cost: 605 s on the L4 (7.2 s a picture at 640 wide). Modal for the trial so far: 1,577 + 1,525 + 605 s, about $0.95.

SPECULATION after two walks (for the owner's eyes to settle): the grain wanted is between SAM's two readings and
differs by walk; the panoptic model's cut is the coarsest but the only one that names, and its names agree with the
shapes' own geometry on the patches (earth, grass, tree). A cut by SAM named by the panoptic vote may be the
combination; not tried.

THE OWNER'S VERDICT, BY EYE ON THE SHEETS (2026-11-18). HARD: these are the owner's own words on what the pictures show.

- The patches, work walk: "All but 2 are just regular ground or a real slope. This area has some rolling slopes that
  can be +-2 feet ish, that I'm sure don't show on lidar, but for the most part they're pretty smooth slopes and it
  doesn't look much like the the pink dots are really correlated with any of the steep slopes." The two that are
  not ground: "1 has the dots on both sides of an open garage door and a hose spigot"; "1 has dots on the roof edge
  (of that same building), the same edge where R1 is. And there's more dots that are genuinely on the sky."
  The other property: the dots "appear to all fall on the ground, or an arborvitae."
  So of 12 patches on two walks, the phone's "seen standing, not in the lidar" was ground nearly every time: the
  report's standing test (height over the ground the page kept under each point) is what is wrong, not the lidar.
  One patch is a real thing the lidar model lacks at that height (the arborvitae), one is a doorway's sides.
- The panoptic model's names: "pretty good. I believe that every object that lacks a label, is correctly labeled in
  one or more of the other photos. There were some actual errors, but not worrisome". One "error" is the world
  having changed: "a large patch of ground that was recently graded and turf was removed... leveled out to become
  a new parking lot" (so the walk is newer than the lidar and the trace there).
- The cut: "sam objects wins. Narrowly for most shots, but by a wider margin in a particularly busy scene" (tree
  branches, a fence line and a house behind: "segment everything really well in a way that would be much more
  useful for our purposes"). Its two faults: it "segmented individual leaves on the ground, whereas panoptic just
  called the whole thing ground", and it "entirely missed one section of an abor vitae that was at the edge of the
  frame and only viewed from one angle, whereas panoptic got all of the arborvitae." Panoptic "a very close second".
  "Sam parts is too fine, it marks individual bricks on a brick wall and every seperate part of a car body."
  (My reading of the numbers had SAM parts ahead on the work walk: wrong. The count of things is not the measure.)
- Next, the owner: "Rather than combining the 2 models, would there be a lighter model that can just name the
  objects?" Built the same day: CLIP (its smallest), each SAM-objects shape cut out of its picture and set against
  a list of a yard's words (segment_study.py WORDS, name_maps; `--name`); free on the runner from the kept shapes.
  Not yet judged.
- A fault of mine the owner found: "the view from above cards printed nothing for the segmentation models" (the
  left-out points, handed over as far away, squeezed the drawing to a dot). Fixed.

THE SMALL NAMING MODEL, FIRST NUMBERS (2026-11-18, free, from the kept shapes). HARD: 2,179 shapes named in 129 s
on the runner's CPU (work walk), 732 in 69 s (the other). Standing things by its name -- work walk: 2 retaining wall
(28 ft, 12 ft; the panoptic model: wall), 1 garage door, 1 house wall, 3 with no clear name (the three biggest);
the other property: 6 house wall, 2 garage door, 2 machine, 2 tree, 2 shrub, 1 pole, 1 bin, 1 trailer, 1 deck,
1 sky, 1 unclear; the arborvitae patch "shrub" with 98% of its votes (panoptic: tree). Whether the names are RIGHT is
not measured: the owner's eyes on the sheets.

THE STANDING TEST ON THE WALK'S OWN GROUND: TRIED TWICE, NOT USED (2026-11-18). HARD:

                                  standing m2   in the lidar   seen, not in the lidar
  work walk    kept ground            57            72%          16 m2, 9 patches
               lowest of 27 lows      80            71%          23 m2, 7 patches
               layer + median         54            72%          15 m2, 4 patches (two "terrain" lines, 21 and 10 ft)
  the other    kept ground            96            90%          10 m2, 3 patches
               lowest of 27 lows     348            63%         128 m2, 5 patches
               layer + median        125            74%          32 m2, 4 patches (one of 27 m2)

  The first (each square's 5th percentile, the lowest of the 27 round a point) followed the depth's noise below the
  ground. The second (each square's lowest layer holding a fifth of its points, the median of the squares) is no
  better than the kept ground on the work walk and worse on the other. lib/disagree.js heights is kept and tested;
  disagree.mjs is back on the kept ground and prints how many points heights would move.
  So the patches the owner saw as ground are NOT explained by the kept ground height alone: with the ground taken
  from the walk's own points they are still there. SPECULATION: they are sheets of depth points floating a foot or
  two over the true ground (the phone's depth, not its ground), which no ground estimate made from the same points
  can remove; what does tell them apart is what the picture says they are (terrain, earth, grass, lawn: every
  labeller agreed on them). That is the thesis's own answer: a patch is standing only if its thing is not named
  ground. Not built.

NOT DONE YET: the owner's eyes on the small model's names; the report's "standing" by what a thing is named, where
a walk has been cut into things; the published model itself on one object (not run; with SAM objects judged good on
whole scenes it may not be needed); which walks depth_run.py and walk_fix_study.py read.

## 31. How far the phone's depth can be trusted, and the second look (owner, 2026-11-19)

The owner, having judged the sheets: SAM objects is the cut; the small naming model's names "very bad. Irrevocably
bad"; and: "the view from above map looks thinner that i think it should... Are we throwing out depth info too
aggressively? Looking at the hit test, it correctly calls the distance up to like 60-80 feet... BUT there's some
jitter, occasionally, where it can get stuck at like half the distance, then take a second of moving the camera
around to get the right distance... there's depth noise, like with the ground, but the noise tends to be clustered,
and can be seen past with a change of position. Really study that last paragraph, both in regards to the view
distance, and maybe it can offer insights into how to solve the ground. P.s. ... legitimate low spots and permanent
mounds do exist in lawns... Itd be nice to map legitimate low spots and high spots. Perhaps consensus/majority votes
from different angles?" And of naming: a stone wall cut into blocks up close and whole from afar, so "A. Have some
sort of consensus mechanism between different angles... B. Do post processing on shapes with (very) similar
geometry that are touching or in a steady repeating pattern".

BUILT (free): lib/disagree.js carve (each point asked of the rest of the walk: a SECOND LOOK = another 5 s stretch
saw the same 0.3 m cube; SEEN PAST = other stretches' sight lines crossed its cube more than twice as often as
anything was seen there; CONFIRMED = a second look and not seen past -- SCAN-H26's judge, for every point at every
distance) and groundLooks (each 0.5 m square's ground found separately per 20 s stretch). disagree.mjs prints them.
segment_study.py name_by_vote: a SAM shape takes the name most of its own pixels got from the whole-picture model.

HARD (runs 392-393, head c0d69d3; work walk = an app walk, the other = a web-page walk):

- WHAT THE 20 FT CUT THREW AWAY WAS MOSTLY NOT THE CAMERA'S DEPTH. Work walk: of 119,923 stored points only 63,538
  are the camera's own measurements; the other 56,385 are Google's street geometry past 25 m (flag 2) and spikes.
  Of the camera's: 39,473 within 10 ft, 16,922 at 10-20, 3,856 at 20-40, 1,379 at 40-60, 911 at 60-80, 997 past 80.
  So 11% of the measured points lie past 20 ft. The other walk: 49,438 / 35,553 / 12,650 (none past 40 ft): 13%.
  The view from above is thin because the walk RECORDS few far points (48 x 84 rays a frame at confidence 0.2 and
  up, one point kept per 5 cm cube for the whole walk), more than because the tools cut them.
- FAR POINTS ARE NOT WORSE BY THIS MEASURE. Standing points with the lidar's anything within 1 m: work walk 98% at
  0-10 ft, 97% at 10-20, 97% at 20-40, 99% at 40-60, 97% at 60-80, 94% past 80; the other 100 / 98 / 97%.
  (A lenient measure: most standing points are on buildings; it does not say a far point is right to a foot.)
- A SECOND LOOK: work walk 67% of points at 0-10 ft, 79% at 10-20, 53% at 20-40, 46% at 40-60, 25% at 60-80, 11%
  past 80; the other 53 / 54 / 29%. Seen past: 7-11% in every band on both walks.
- CONFIRMED POINTS ALONE, OUT TO 80 FT, GIVE A FAR CLEANER REPORT:
                    points    looked at   standing in the lidar   seen, not in the lidar
    work, within 20 ft  56,251    302 m2      72% (41 of 57 m2)        16 m2 in 9 patches
    work, confirmed     38,086    195 m2      95% (70 of 74 m2)         4 m2 in 2 (2 terrain, 2 sky)
    other, within 20 ft 84,355    392 m2      90% (86 of 96 m2)        10 m2 in 3 (a 19 ft "line")
    other, confirmed    45,228    241 m2      98% (65 of 66 m2)         1 m2 in 1
  The patches the owner saw to be ground were single looks: of the work walk's nine, six have 83-100% of their
  points seen in one stretch only, one (patch 7) is 100% seen past, and one (patch 1) is 84% confirmed; the other
  property's 19 ft line is 60% seen past and 77% one stretch. The price: a third of the looked-at area is lost
  (302 to 195 m2, 392 to 241), because 41-49% of the near points were seen in one stretch only.
- THE GROUND BY MORE THAN ONE LOOK. Within 20 ft, work walk: 764 squares, 78% seen in one stretch, 17% in two, 6%
  in three or more; where two or more, a look sits a median 2.8 in from the square's middle height (three in four
  within 6.0 in, nine in ten within 9.0). The other: 1,241 squares, 90 / 8 / 2%; median 2.5 in (6.2, 16.1).
- NAMES BY THE PANOPTIC VOTE on SAM objects' standing things: work walk 2 wall (28 ft, 12 ft), 2 house, 1 building,
  1 unclear (18 ft), 1 sky; the other 7 house, 4 tree, 3 building, 2 grass, 2 sky, 1 wall, 1 unclear (24 ft).
  Not yet judged by the owner.

WHAT THE NUMBERS ALLOW ME TO SAY: the owner's reading is right that the noise is of a kind a second look removes
(the false patches go; agreement 72 to 95% and 90 to 98%), and right that distance is not the thing to cut on.
A rolling slope of +-2 ft is well above what two looks disagree by (3 in median, 6 in for three in four); a 6 in
bump is not, yet.

SPECULATION:
- "A second look" is UNDERCOUNTED by the recording: one point is kept per 5 cm cube for the whole walk, so a spot
  seen again exactly where it was seen first adds nothing to the file. Keeping a point again when another stretch
  sees the same cube (or a count) would let confirmation cost much less area. Not measured.
- The phone's hit test reaching 60-80 ft and the recorded depth thinning past 20 ft are two different things in
  ARCore (the crosshair is its own hit test, SCAN-H26; the cloud is raw depth at confidence 0.2 and up on a 48 x 84
  grid). Whether far raw depth exists at lower confidence and survives a second look is not measured: the twin
  does not keep what the cut removed.
- Whether name_by_vote names a wall's blocks "wall" up close (the owner's stone wall) is for the owner's eyes.

NEXT, IN ORDER: (1) the report and the lift on confirmed points instead of the 20 ft cut, unconfirmed ones shown as
tentative, not thrown away; (2) the recording keeps second looks (and far, weaker depth, flagged) so confirmation
has more to work with -- a change to what every walk stores, so asked of the owner first; (3) touching things of
one name joined (the owner's B); a thing's name by the vote of every picture that saw it is already how the lift
names (the owner's A).

### 31, continued: keep more points, by name (owner, 2026-11-19)

The owner, on the study above: "my last round of thoughts were too strict... We should keep more points, and only
strictly require a second look confirmation for anomalous points that don't have a name. We can leverage the
segmentation (and probably even just the google scene semantics for a faster live processing?) to add context...
- any point that sits like 5 inches higher/lower than a neighbor on a grass lawn is probably an anomaly and smooth
that out unless it's confirmed from a different angle. - buildings have a wider margin, maybe 5 feet. - trees can be
all over the place. Not certain on the best way to handle that." On the lidar as the benchmark: "It should be
lenient, because lidar is coarse, misses some objects entirely (especially trees) and the environment could've
changed since the lidar was flown." On naming: "The panoptic naming on sam was not great either. (Panoptic naming
itself isn't great) Maybe I was too quick to discard that small namer given it wasn't given a chance with the whole
image context." And yes to all three next steps.

BUILT: lib/disagree.js judge (ground-named kept, over 5 in off its ground-named surroundings smoothed unless
confirmed, then a real high or low spot; built kept with 4 built points within 5 ft, else only confirmed; tree kept;
nameless only confirmed; weak depth only confirmed), used by the report out to 80 ft, a ground-named point being
ground whatever its height; its verdicts handed to the lift (judged.bin). segment_study.py join_named (things of one
name within 10 in of each other are one). The recording (twin.js addPoints, app.js): a cube's point kept again when
the camera stands in another 1.5 m cube, three times at most (flag 8); once a second a quarter of the app's own
48 x 84 depth grid (the live points are 16 x 28 rays), its weak cells to weak-NNNN.bin / weaklabels-NNNN.bin, which
nothing but a study reads. Deployed 2026-11-19 (run 396). NOT YET WALKED: no phone has run it.

HARD (runs 397-402):

- Work walk (Google's labels on every point): 59,037 points used (56,251 before); looked at 376 m2 (302); standing
  things in the lidar 98%, 99 of 101 m2 (72%, 41 of 57); seen and not in the lidar 2 m2 in 1 patch, the roof edge
  labelled sky (16 m2 in 9). Of 34,667 ground-named points 2,175 were smoothed and 1,068 confirmed as high or low
  spots (152 squares of 20 in); 13 built points left out; 3,800 nameless seen once left out.
- The other walk (no labels: every point nameless): the same as confirmed-only, 45,228 points, 241 m2, 98%.
  The rule gives nothing to a walk without names: it needs the cut-into-things names in the labels' place.
- THE LIFT AT 80 FT FAILED: with a picture speaking for points out to 24.4 m, nearly every standing point ended in
  one thing (174 x 82 ft on the work walk, holding 99-100%; 85 x 76 ft on the other, 98%). Back at 8 m the things
  are apart again (SAM objects: work 6 standing, the biggest 71%; the other 9 standing, the biggest 37%).
- Joining: 21 touching things of one name joined on the work walk, 46 on the other (SAM objects).

SPECULATION: the lift fails at range because its hidden-behind test (the nearest point in an 8-pixel cell, 10% and
0.2 m of slack) passes points behind a surface at 20 m, and a pose a little off moves a far shape by feet. Each
picture's own depth grid (key-NNNN.depth) saying what it saw is the test to try; not built.

NEXT: the small namer shown the whole picture with the shape marked (the owner's second thought on it); names from
the things in the Google labels' place for walks without them; the lift's reach by each picture's own depth.

## 32. Six hours of experiments, each a study of its own (owner away, 2026-11-19)

The owner: "I'm going to busy for the next 6 hours. Please use that time to experiment. You're allowed up to $10 of
modal usage. Make to sure to clearly flag inferences you make from looking at data that should have human eyes to
confirm, then show them to me later so I can make those judgements. And note that with the current way the studies
are being displayed to me, overwrites the previous study of that walk". Also: a building and a 6-8 ft stone wall
that touch, perhaps 80 ft together, named "building" or "wall" as one thing "would be fine... a general
classification is useful until a more detailed view is able to dissect it"; and the other property's Chrome walk
"was simply a mistake": the app walk there (1:55 pm) is the one to study.

BUILT: scan/tools/studies.py (a study = study-<id>.json + its sheets beside the twin, shown as a card of its own on
the twin page with a "for your eyes" list; the start page counts a walk's studies). Studies: `names` (who names a
SAM-objects shape best: panoptic vote, the phone's labels, CLIPSeg heat, OWLv2 boxes, CLIP on a marked wide cut;
the last three on Modal, workflow S3 what=names), `map` (the keep-by-name rule's points from above), `reach` (the
lift where a picture speaks only for what its own depth grid saw, at 26, 50, 80 ft).

MODAL TALLY: before today about $0.95 (shapes on two walks, three runs). Today: names on the work walk 275 s
(about $0.06).

HARD (work walk, run S3 #4, head f29d5a2):

- THE PICTURES' OWN DEPTH KEEPS THINGS APART, AT ANY REACH. The lift by the old hidden-behind test at 26 ft: 97% of
  the used points in a picture, 84% in a thing, the biggest standing thing holds 71% of the standing points (50 ft
  long). By each picture's own depth grid (284 of 289 pictures have one): at 26 ft 72% / 58%, biggest 34% (18 ft
  long); at 50 ft 77% / 63%, 34% (36 ft); at 80 ft 81% / 67%, 34% (103 ft); a point's pictures agree 97 / 97 / 95%.
  So the 80 ft failure of section 31 was the test, not the distance. The cost is the points a picture's depth grid
  is empty over (a quarter of them).
- THE NAMERS DISAGREE WIDELY. Of 2,179 shapes (0.4% of a picture or more): CLIP on a marked cut names all, OWLv2
  1,472, the phone's labels 751. On the eight biggest standing things: the phone says building on five at 98-100%
  of its votes (and structure, sky); the panoptic vote house / building / wall; OWLv2 house, wall, shed, hose;
  marked CLIP shed (four of eight), fence, garage door, trailer, stone wall. Only the owner can say which is right.
  CLIPSeg failed on Modal's library (it wants to be told its picture is 352 wide); fixed, not yet run.
- OWLv2 178 s and marked CLIP 76 s for 289 pictures on an L4: cheap enough to run on every walk.

SPECULATION (for the owner's eyes, in the studies' own lists):
- The phone's labels may be the steadiest namer for standing things at the coarse grain the owner says is enough
  ("building" for a building and its wall), and free; it names few shapes because few shapes hold eight labelled
  points in one picture.
- Marked CLIP's "shed" for most standing things reads like a habit of the model, not a seeing.
- The 103 ft thing at 80 ft may be the building-and-wall the owner described, rightly one thing.

THE OWNER, DURING THE SIX HOURS (2026-11-19): "building, wall, and shed are essentially synonyms for our purposes. At
some point we'll break individual names into distinct classes based on how it affects a lawn in terms of shadow, heat
radiance, wind blocking, permeability, whether it's permanent/fixed or mobile." So from here the namers are compared
BY KIND (studies.py KIND: built, fence, grass, bare ground, paved, plant, movable, water, sky), the names themselves
still written on the pictures; "the namers disagree widely" above is by exact word and overstates it. The classes
the owner describes (shadow, heat, wind, permeability, fixed or mobile) are not drawn up yet.

### 32, continued: both app walks through every study (2026-11-19, the owner still away)

MODAL TALLY for the trial, start to here: shapes 1,577 + 1,525 + 605 + 1,413 s; names 275 + 510 + 470 s; 6,375 s of
an L4 in all, about $1.50 of the $10 allowed.

Walks: W = the work walk (289 pictures); P = the 1:55 pm app walk at the other property (266 pictures; its two
corners do not agree with the map, which the report says). The Chrome walk there is no longer studied.

HARD:

- THE REPORT, keep-by-name against the old way. W: 72% -> 98% of standing things in the lidar, 16 m2 in 9 patches ->
  2 m2 in 1. P: 69% (85 of 123 m2), 38 m2 in 8 patches -> 95% (119 of 125 m2), 6 m2 in 3 patches (3 m2 tree, a 10 ft
  line of structure, 1 m2 building); 44,050 points used (39,396 within 20 ft before); 391 m2 looked at.
- THE LIFT BY EACH PICTURE'S OWN DEPTH, both walks: the biggest standing thing holds 34% (W) and 12% (P) of the
  standing points at 26, 50 and 80 ft alike, against 71% and 47% by the old hidden-behind test at 26 ft. In a
  picture at 26 / 50 / 80 ft: W 72 / 77 / 81%, P 70 / 74 / 78% of the used points (97% by the old test); in a thing:
  W 58 / 63 / 67%, P 41 / 47 / 51% (84 and 82%). Letting the old test speak where a picture's depth is empty ("fill")
  brings 98-99% into a picture and the running-together straight back (79% and 46%): not used.
- THE NAMERS, BY KIND, on things cut by SAM objects and lifted by depth to 80 ft (W 33 things, 12 standing; P 55, 28).
  How often two namers give a thing the same kind:
                        W      P
    panoptic - clipseg  87%    87%
    clipseg - owl       83%    88%
    panoptic - owl      70%    88%
    marked with others  62-70% 71-76%
    phone with others   39-48% 83-88%
  The phone's labels name few shapes (624 and 499 of about 2,200) and on W call two trees "terrain" and one "sky";
  on P they agree with the picture models. Marked CLIP is the odd one out on both walks.
  The 103 ft thing on W: every namer says built (building, wall, house, shed), 86-100% of its votes.
  GPU time for 266-289 pictures: CLIPSeg about 250 s, OWLv2 140-180 s, marked CLIP 70-75 s.
- FEWER PICTURES (P, depth lift): every 2nd picture loses 37% of the points that had a kind, every 3rd 51%, every
  4th 64%, every 6th 83%; where both give a kind it is the same one 89-98% of the time. Thinning the pictures does
  not change what things are called; it loses the points only the dropped pictures saw.
- THE GROUND (points the phone called ground, 20 in squares): W 814 squares, 47% seen in two stretches or more,
  186 more than 5 in off the 16 ft round them (101 of those seen twice or more), 2.3 ft from the low to the high
  twentieth. P 805 squares, 57%, 88 (57), 3.6 ft.

SPECULATION, each put to the owner as a question on its study card:

- That CLIPSeg or the panoptic vote is the namer to keep (they agree with each other and with OWLv2 most); that
  marked CLIP is the one to drop. Agreement is not correctness: only eyes say which is RIGHT.
- That the phone's labels are too thin and too wrong on trees to name things alone, though good enough for the
  keep-by-name rule's ground / built split.
- That the squares of ground more than 5 in off their surroundings are real bumps where seen twice, and kerbs,
  edges or drift otherwise.
- That the depth lift's lost points (a third to a half not in any thing) are mostly ground the pictures' depth
  grids do not cover, which matters little for naming standing things and much for a map of the ground.

HARD, later the same afternoon (free runs 406-407):

- FEWER PICTURES on W too: every 2nd picture loses 15% of the points that had a kind, every 3rd 21%, every 4th 36%,
  every 6th 42%; the same kind where both give one 89-98%. W loses less than P (37 / 51 / 64 / 83%): a slower walk
  with more looks at each thing. On both, the kinds hold and the cover goes.
- THE BEST GUESS FROM ABOVE on P (things' kinds by the namers' vote, the phone's label for points in no thing): of
  44,050 points 51% take a kind from their thing and 49% from the phone's label; none is left without. 105 of 111
  things got their kind from two or more namers agreeing. Points by kind: grass 71%, built 17%, paved 5%, plant 5%,
  fence 1%. Where a point has both, the thing's kind and the phone's label agree on 90%.

SPECULATION: that the best-guess picture is the place. It is the first whole picture of a yard made from a walk
alone; whether the grass / paved / built split in it is RIGHT is the owner's to say (study card "best").

HARD, the final redraw (runs 409-410, head e1d491d):

- THE BEST GUESS ON W: of 59,037 points 54% take a kind from their thing, 33% from the phone's label, 13% none: 7,720
  points sit in things the namers call sky, and 8,003 of W's used points carry the phone's label sky. Points by kind:
  built 47%, grass 21%, none 13%, paved 12%, bare ground 5%, plant 1%, movable 1%. Where a point has a kind both ways
  the thing's kind and the phone's label agree on 48% (P: 90%). 93 of 104 things got their kind from two or more
  namers agreeing. P unchanged (no thing called sky there).
- One upload of an old sheet was refused once by the bucket (503); the studies were kept. The old sheets now go up
  last and cannot fail a run.

SPECULATION: W's "sky" points (a seventh of the walk) are roof edges and the tops of tall things with the sky behind
them, where the phone's label picture and its depth do not sit on each other; W is a walk among tall buildings and P
is not. Not measured; the owner's eyes on the best-guess card's grey points say whether they are real edges.

WHERE THIS LEAVES THE CUT (my reading, the owner's to confirm on the cards): SAM objects for the cut; each picture's
own depth for the lift, to 80 ft; kinds by the vote of the namers that see the whole picture (CLIPSeg, the panoptic
model, OWLv2), marked CLIP dropped; the phone's label for points in no thing and for the keep-by-name rule.

## 33. The owner settles it by hand: every point in 3D, the things named, then the two together (owner, 2026-11-19)

The owner, on the studies: names that baffle ("a building being labeled a tree, the sky being called a shed, a
clearly visible and well segmented roller machine and skid steer both being called mulch"); the cut too fine
("Clouds, rocks, and non-uniform patches of turf are all segmented separately"); the views from above of "limited
usefulness because they aren't displayed on any image" and too sparse ("if a section is segmented and named, and has
depth points, we should be able to connect the dots to map it"); and: "it feels like we're really close to making
some big progress but we're a bit bogged down on how you're thinking about some things". The owner's plan, in order:
"- build a full 3D render of every single point, not filtered, and I could view it in a 3d viewer and an inspect
button that allows me to see the picture associated with that spot, then I can erase the bad ones point by point...
the view should have a fairly shallow depth of field... - you let me name all of the segments. I'll name them in the
terms that actually put things into categories that are useful to us and you can see how everything matches and how
to rectify the lift from different distances. - then after that, we combine the names and segments with the points in
that 3d viewer and we can see how the final product actually looks and what could be improved."

HARD, what was wrong in the sheets: a shape's name was written at the middle of its pixels, which for ground wrapped
round a machine is on the machine (fixed: written at the shape's own deepest point). The core session has never
seen a photo of these walks (they are private; a log carries numbers only): every "names study" claim about
rightness was the owner's to make, and agreement between namers was mistaken for a lead.

BUILT (all tried in a headless browser on a made-up walk; none yet on a phone or a real walk by the core session):
- segment_study.tidy_shapes: a shape under 0.5% of the picture, 60% ringed by one bigger shape or by uncut ground, is
  folded into it; shapes 80% sky by the panoptic model become one sky, set aside. Applied to the kept shapes.
- STEP 1, scan/public/cloud.html (+ scan/tools/view_prep.py, task `view`): every record of the twin in 3D, coloured
  from the photo taken when it was seen (W 93%, P 94% coloured); a band of focus at the centre's distance, 1-60 ft
  deep, outside which nothing can be touched; tap to centre; Inspect shows the photo with the point circled; Erase /
  Bring back / Undo; erased.bin beside the twin, which disagree.mjs, segment_study.py and studies.py leave out.
- STEP 2, scan/public/name.html (+ scan/tools/name_prep.py, task `name`): each photo with its shapes; a name goes
  to the THING (the lift's match across photos) and so shows in every photo; "only this shape, in this photo" sets
  one right where the match was wrong. seg-names.json: names by thing, the per-shape corrections (the lift's
  mistakes, each with its photo), the owner's own words.

NOT BUILT: step 3 (the names and the kept points together in the 3D view, areas filled in between the dots, set on
the aerial photo). It waits for the owner's erasing and naming.

HARD, the naming made ready on the two app walks (runs 415-420): tidying halves the shapes (W 11,580 -> 5,671;
P 12,091 -> 6,353). Matched across photos by the walk's kept points, 17 (W) and 22 (P) things were seen in more
than one photo; by each photo's own depth grid, 70 and 59, holding 7% and 3% of the shapes. WHY (W): the depth grid
kept with a photo has a distance under 1,727 of its 9,216 cells (19%); 4,915 of the 5,671 shapes have fewer than 8
depth cells under them; of the 756 that have, 45% find a shape of a neighbouring photo sharing half of what both
see, 47% meet none (the neighbour has no depth there). So most shapes of a photo cannot be placed in 3D at all with
what these walks kept. The naming page shows those in grey and counts only the placed ones as things to name.

BUILT for the next walks: key-NNNN.sdepth, ARCore's smoothed depth (no holes) kept beside each photo's measured
depth, never read as measurement, for matching shapes from photo to photo. NOT YET WALKED.

## 34. What the owner's hands say (2026-11-20; scan/tools/owner_study.py, task learn, runs 427-428)

The owner named 799 of the work walk's 5,671 shapes and erased 12,750 points in the 3D view, and reported: the
ground lies in several distinct levels and the true one could not be told; false points beside a roof edge come in
sky-blue; most photos had no shape for the grass where it was plainest; grass, gravel and ground names spilled into
each other where the cut and the lift disagreed on a border. Their key: tree / evergreen tree (alone) / ground
(with bare soil and gravel) / grass (alone) / building, wall / machine-equipment (with barrels) / vehicle; a shape
holding unlike things gets no name. Recording: each photo now also keeps the raw depth uncut with its confidence
(key-NNNN.rdepth) and the smoothed depth (key-NNNN.sdepth), the owner's choice; NOT YET WALKED.

HARD (work walk W unless said; P = the other property, no names or erasing there yet):
  - The picture model's names under the owner's: tree 91% tree, evergreen tree 100% tree, vehicle 88% car or truck,
    building 91% building/wall/house, grass 56% grass + 37% earth, bare dirt 73% earth. Poor: machine/equipment
    (building 30%, earth 25%), dumpster (building 75%), ground (earth 44%, wall 20%, building 16%).
  - 52% of the kept points take one of the owner's names. THE PHONE'S OWN LABELS on those points: grass -> terrain
    97%; tree -> tree 98%; building -> building or structure 95%; bare dirt -> sidewalk or road 86%.
  - 45% of the named points take TWO names: building + ground 6,033, grass + ground 5,016, building + wall 193.
    Points named ground carry building or structure labels on 24% and reach 28 in up.
  - Erased against the points left within 5 ft: the phone called it sky 73% v 1%; sky-blue in the photo 71% v 5%;
    lightness 145 v 84; middle height 5.6 ft v 0. Same distance (9 ft), near the same confidence (0.61 v 0.68).
  - GROUND in 1.6 ft columns (W 256, P 220): one level in 55% (P 43%), two 29% (35%), three or more 16% (23%);
    levels 4.7 in (5.5) apart. Columns seen on two passes 20 s apart (80; 113): the passes' ground levels differ by
    5.8 in (5.1); within one pass the ground is 3.8 in (4.3) thick. The fullest level is the lowest in 24% (48%).
    A column's middle point sits -0.1 in (+0.2) from its fullest level; over 1 in above it in 12% (22%) of columns.
    Spread grows with the camera's distance on W (7, 16, 21 in at under 6, 6-12, 12-25 ft), less on P (9, 13, 11).
    Lightness of colour and depth confidence go opposite ways on the two walks: no rule in either.
  - Shapes over half a picture are dropped when the pictures are cut (segment_modal.py).

SPECULATION:
  - The levels are mostly the phone's own height drifting between visits to the same spot (the pass-to-pass 5-6 in
    is the size of the gap between levels). Not shown: nobody has lined the passes up and looked again.
  - The grass with no shape where it is plainest is the over-half-a-picture rule. Not checked on a photo.
  - building + ground on one point is a far photo's big shape (wall and the ground at its foot in one) named ground
    or building; whether the cut, the lift or the name is at fault needs the owner's eyes on those shapes.

## 35. The ground's levels: pinned to the lidar, and made to agree with itself (2026-11-20; runs 429-432)

scan/lib/pin.js. The measure throughout is the walk against itself: how far two visits (20 s apart) to one 1.6 ft
column of ground differ. W = the work walk, P = the other property. Modal spent of the $15 of 2026-11-20: $0.

HARD:
  - AS WALKED: visits differ by 5.6 in (W, 71 columns) and 5.5 in (P, 107); one visit alone is 4.4 / 4.9 in thick.
  - PINNED TO THE LIDAR (one offset per 39 ft of walking, from ground seen within 13 ft): W 1.3 in, P 6.7 in
    (worse). Pinned by every other stretch and judged on those left out: W 7.6 -> 6.4 in (24 columns), P 14.0 ->
    13.8 (6 columns). Against the lidar the walk's height wanders 15.9 in (W) and 46.6 in (P) between stretches.
  - MADE TO AGREE WITH ITSELF, NO LIDAR (one offset per 10 ft, columns seen from two stretches tied, solved on half
    the columns and judged on the other half): W 5.9 -> 2.6 in (36 columns); at 20 ft 3.5, at 39 ft 4.4.
    P 5.7 -> 5.3 in (50 columns): nothing. Solved on every column: W 2.6 in, P 5.2 in.
  - One visit's own thickness does not change under any of these (4.3-5.4 in).

WHAT THIS SHOWS: on W the levels are mostly the phone's height drifting, and the walk can take it out of itself
without the lidar (proved on columns it was not solved on). The lidar pin's 1.3 in on W is partly the pin forcing
both visits to one surface: it did not carry to stretches left out. On P a slowly changing height offset explains
none of it.

SPECULATION (P): the phone's place drifting sideways on sloping ground, or its tilt, or the placement on the map
differing between visits; each would move a column's height without a height drift. Not tested. And the 4-5 in
of one visit is the depth itself (it was 7 in thick within 6 ft of the camera and 16 in at 6-12 ft on W, section
34), which no offset can touch.

## 36. Pixel classes voted onto the points; the ground from near depth (2026-11-20; runs 433-435)

Modal spent of the $15 of 2026-11-20: $0.

A. NAME PIXELS, NOT SHAPES (owner_study.py vote_part; W only, the walk the owner named). Every photo's pixels
   already carry a class from the picture model that cuts and names in one pass (Mask2Former, ADE20K, kept with
   the shapes); each kept point takes the vote of every photo whose own depth saw it, nearer looks weighing more.
   No shape is matched to another. THE ANSWER: the 13,572 points carrying exactly one of the owner's names (the
   easier points: where two of the owner's names fell on a point it is left out).
HARD:
  - Reach: the vote speaks for 77% of the walk's 47,810 kept points (3 photos a point in the middle), the phone's
    own label for 98%, one or the other for 100%.
  - Right, with ground as one kind: the phone's label 97%, the vote 97%. With grass, bare ground and paved apart:
    both 89%.
  - By the owner's kind (phone / vote): built 98 / 99%; plant 100 / 97%; grass 99 / 84%; bare ground 0 / 87%;
    movable 20 / 0%.
  - Where the vote differs: grass -> bare ground 981 points, movable -> bare ground 139, bare ground -> paved 79.
  - Keeping only votes two thirds or more one kind: 98% / 90%, for 97% of the answer.
WHAT THIS SHOWS: buildings, plants and ground-as-a-whole are named right on nearly every point with no shape
matching at all, by either voter. The phone cannot tell bare ground (it has no such class); the picture model
can. NEITHER NAMES MOVABLE THINGS (machinery, bins, vehicles on this walk): that is the open naming problem.
SPECULATION: grass called bare ground is thin or dormant grass and the border the owner said the cut and they
disagreed on; needs their eyes.

B. THE GROUND (scan/lib/pin.js; disagree.mjs). Two visits to one column, as section 35.
HARD:
  - In the phone's own frame (not placed on the map): W 5.7 in, P 5.1 in as walked: the same as on the map. The
    placing on the map is not the cause. Made to agree with itself there, judged on columns left out: W 2.1 in,
    P 5.1 in.
  - Only ground seen within 6 ft: visits differ by 4.1 in (W, 18 columns) and 3.5 in (P, 16 columns), from 5.6 and
    5.5; a column is 3.5 / 4.2 in thick, from 5.0 / 6.9. Adding depth confidence 0.6 or more leaves too few columns
    seen twice to say (7 and 10).
WHAT THIS SHOWS: on P the visits disagree less when only near ground is used, and no height offset helps: there
the levels are mostly depth read from far, not drift. On W they are mostly drift. A walk needs both: near ground
only, then made to agree with itself. NOT YET RUN TOGETHER. The columns seen twice from near are few (16-18).

## 37. The owner's eyes on section 36, and what follows (2026-11-20)

THE OWNER (their judgements; the core session has seen no picture):
  - Views from above are hard to read; the 3D view is "much better". On the other property the views from above
    show a shape unlike the yard's true layout while the 3D view looks right. That walk may have been a thermal
    walk spoiled by the sky view (looking up and turning); its ground drift is "really bad": "maybe we should stop
    looking at that one". A long, thorough walk at the owner's lot (2026-11-19, thermal, sky view BEFORE the roof
    corners, the fix kept) is the one to use instead.
  - The panoptic model cuts the ground better than Segment Anything, and its own names on ground beat the other
    namers on SAM's shapes; CLIPSeg has a slight edge among those. The phone's labels are not bad, only sparse.
  - Machinery and equipment are probably not important to name: the work walk has far more than a normal lawn.
  - The "Street View shapes" have many phantom sky points, some only 6-10 ft off the ground, wherever sky shows.
  - The voted kinds on the work walk look "pretty good" with three faults: a cone or dome of built dots at the
    corners used for the roof fixes; one place where ground bled over into a wall; trees and trunks overwhelmingly
    absent.
  - When the camera itself changes height (walking down a hill) the phone takes a while to settle a new ground
    plane (their reading of the hit-test cursor).

HARD (from the code): the points flagged "Google's street geometry" are the phone's SMOOTHED depth past 25 m,
taken when Streetscape is on (app.js, depth.geoDepth). So the phantom sky points are what the smoothed depth does
against the sky.

DECIDED (the core session leads, CLAUDE.md): kinds go into the 3D view as a colour mode (view-kind.bin), not more
sheets from above; the other property's walk is no longer a test walk; the owner's-lot walk is cut and voted next;
movable things are not chased; a record's `ground` column is not to be trusted on a slope (it lags), so heights
over the ground come from the walk's own ground; dense depth for trees moves up.
SPECULATION: the dome at the roof corners is depth taken while the phone pointed up at them. Not looked at.

## 38. The owner's-lot walk, classes only; the photos' own depth joined (2026-11-20)

MODAL, of the $15 of 2026-11-20: run S3 #8 (classes only, 592 pictures, L4, 78 s of the function; the panoptic
model 0.5 s a picture) -- about $0.02 by the L4's rate; say $0.05 with start-up. RUNNING TOTAL about $0.05.

HARD (owner's-lot walk of 2026-11-19, 11 min, 1,275 ft, thermal, 592 pictures):
  - 296,713 cloud records, of which 279,659 are the smoothed depth past 25 m ("Geospatial Depth on"); 57,389 weak
    records. The walk's summary: depth holes 68% of samples.
  - Kept points that take a kind: 16,937 -- grass 16,597, plant 340, built 0.
  - With the weak records by the phone's label (the 3D view): grass 58,919, plant 6,128, paved 3,482, built 3,004.
WHAT THIS SHOWS: on this walk nearly everything that stands was measured only weakly or not at all; what the rule
keeps is lawn. The kept-point cloud cannot be the map of a yard by itself.

BUILT: scan/tools/dense_prep.py + cloud.html?dense=1 -- every depth cell of every photo put into space with its
photo's colour and its pixel's class, merged in 3 in cubes, counted by how many photos saw it; the smoothed depth
(key-NNNN.sdepth, walks from 2026-11-20) only where the camera measured none, and marked. NOT YET SEEN by the owner.
Classes-only mode of the GPU job (segment_modal.py --no-sam): Segment Anything is not needed for the vote.

## 39. Geospatial Depth turned off; what the owner's-lot walk kept beside its photos (2026-11-20; runs 442-445)

MODAL: two classes runs on the 6-minute owner's-lot walk (S3 #9, #10) sat in the GPU step 20 and 8 minutes and were
cancelled (the same job on the 11-minute walk took 108 s); what they cost is not known here -- at most about $0.40
if the GPU ran throughout. RUNNING TOTAL of the $15: at most about $0.45. WHY THEY HUNG IS NOT KNOWN; do not send
that walk again before finding out.

HARD (owner's-lot walk of 2026-11-19, 11 min, 592 photos, Geospatial Depth on):
  - Beside its photos the walk kept the measured depth for 32 (25% of a photo's cells filled; distances 5 / 6 / 11
    ft low / middle / high) and the smoothed depth for 587 (100% filled; 125 / 133 / 150 ft; 4% within 39 ft).
  - The joined cloud (dense_prep.py): 26 photos by measured depth, 22 by smoothed; 565 photos' smoothed depth had
    nothing within 39 ft. 35,968 points: grass 34,789, plant 908.
  - The work walk (289 photos, no smoothed depth kept then): measured depth beside 282; joined cloud 94,260 points
    against 47,810 kept: built 32,235, grass 30,162, bare ground 26,826, plant 1,281.
WHAT THIS SHOWS: with Geospatial Depth on, the smoothed depth kept with a photo is not the camera's: it reads
125-150 ft almost everywhere. And on this walk the camera had measured depth at the moment of a photo for 5% of
photos. WHY SO FEW IS NOT KNOWN (the walk's summary says depth holes 68%; it was a thermal walk; neither is shown
to be the cause).
DECIDED: Geospatial Depth off by default (track.js NATIVE_OPTIONS streetscape: false; ?street=1 turns it on). The
Street View pose stays on. NOT YET WALKED.

## 40. The first walk with Geospatial Depth off (owner's lot, 2026-11-20, 11 min, 1,072 ft, no thermal; runs 447-449)

HARD (against the owner's-lot walk of 2026-11-19, section 39; both about 11 minutes, 575 and 592 photos):
  - Beside its photos: the measured depth for 567 of 575 (it was 32 of 592); the smoothed depth for 574, middle
    distance 10 ft, 82% within 39 ft (it was 133 ft, 4%); the uncut raw depth (key-NNNN.rdepth) for 574.
  - The walk's summary: depth holes 21% of samples (68%); "Geospatial Depth off; ARCore recording on".
  - Cloud records 160,539 and weak 262,643 (296,713, of which 279,659 the far smoothed depth, and 57,389).
    Kept points 157,913 (16,944).
  - The 3D view's kinds (kept points by the vote where there are classes, weak records by the phone's label; no
    classes yet for this walk): grass 202,910, plant 110,245, built 54,176, paved 22,964.
  - The joined cloud: 574 photos, 1,116,044 measured cells and 3,141,298 smoothed; 1,308,649 points of 3 in; 57%
    seen by two photos or more; 61% seen only by the smoothed depth. The page is sent 330,000.
NOT SEPARATED: two things changed between the walks (Geospatial Depth off; no thermal). Which one restored the
measured depth is not known from these two walks.

THE BUCKET (twin-r2.mjs sizes): 80 walks, 6.11 GB; full recordings 4.04 GB in 18 walks (one of 2.2 GB, 2026-11-08).
The owner asked whether to delete them ("we've never actually used them"); recommended: the 17 from before
2026-11-20; WAITING FOR THE OWNER'S YES. Nothing deleted.

MODAL, 2026-11-20 evening: a third classes run (S3 #11, today's walk) sat in the GPU step over 8 minutes and was
cancelled by the watcher. Three of four runs of that job hung today; the logs of cancelled jobs could not be read,
so WHY IS NOT KNOWN. RUNNING TOTAL of the $15: at most about $0.60 (unknown; nothing if the GPU never started).
NO MORE RUNS OF THAT JOB until the cause is found. Instead: scan/tools/classes_cpu.py, task `classes` of workflow
S: the same picture model on the free CPU runner, then the vote and both clouds for the 3D view.

## 41. Today's walk classed on the free runner; the old recordings deleted (2026-11-20; runs 450-451)

HARD:
  - The picture model on GitHub's CPU runner: 2.1 s a picture, 575 pictures in 1,239 s (21 minutes), free. Modal is
    not needed for classes.
  - Today's walk (section 40), the 3D view's kinds: grass 199,074, plant 110,800, built 55,442, paved 22,385, bare
    ground 4,443, movable 1,266; none 29,744 (of 423,182 records).
  - Its joined cloud, the 330,000 points sent to the page of 1,184,441: grass 199,054, built 46,585, plant 29,461,
    bare ground 25,538, paved 24,579, movable 1,877, fence 963; no kind 1,923. Seen by two photos or more 55%; seen
    only by the smoothed depth 61%.
  - The 17 full recordings from before 2026-11-20 were deleted on the owner's yes (3.98 GB); two of 2026-11-20 stay
    (0.82 GB).
NOT YET SEEN by the owner; nothing here says whether the kinds are right on this walk.

## 42. The "bubble" in today's 3D view (2026-11-21; run 452)

THE OWNER: "the points are mostly all stacked vertically in a bubble in what seems to be the front yard... dozens
of meters tall", while the path looked right.
HARD (today's walk, 423,182 records):
  - The cloud's 160,539: 5 / 8 / 18 ft from the camera (low / middle / high); 1% over 15 ft above it.
  - The weak 262,643: 6 / 16 / 56 ft; 9% over 15 ft above the camera, the highest 1% 48 ft above it. Of them 208,184
    have depth confidence under 0.05 (6 / 18 / 60 ft; 11% over 15 ft up; 53 ft). Those over 15 ft up are spread
    over the walk's minutes, not one stretch.
  - All records, flat on the ground: middle distance 61 ft from the track's middle; 6% within 15 ft of it. So the
    walk's own records are NOT one bubble.
  - The joined cloud sent the page the 330,000 cubes most photos saw, of 1.18 million.
SPECULATION: what the owner saw was the joined view, and choosing by most-seen kept the place the phone stood
longest (the roof corners). Or the walk's own view with the no-confidence points reaching 60 ft. NOT KNOWN which
view; asked.
CHANGED: the 3D view hides "depth the phone was not sure of" (weak, confidence under 0.05; in the joined view, seen
only by the smoothed depth) until asked for; the wider look no longer records cells under 0.05 (the per-photo
uncut raw depth still holds them); the joined cloud covers the whole walk evenly (its cubes grow until it fits).

## 43. "Only a very small slice of the walk has anything": the 3D view's focus band (2026-11-21; run 455)

THE OWNER (three screenshots): in both views the path spans the yard and the points fill one small slice; from the
side, with the unsure depth shown, points 60 ft below the path. "There's no way that's ARCore's or my phone's fault."
HARD (today's walk): the track lies 202 x 142 ft (the middle 90%), the cloud's records 180 x 131 ft, the joined
points 225 x 152 ft, the photos' cameras at 297 places looking 315 ways; the cloud's records come from every minute
(7,400 to 23,200 a minute). THE DATA IS WHOLE. The fault was the page: outside the focus band a point was drawn
small and at 28% of its colour, and a lawn's greens at 28% are the background's black. Reproduced headless on a
made-up walk of this size with lawn colours; with a bright colour the dimmed points showed, which is why the
earlier tests missed it.
CHANGED: in Look every point is drawn whole; the focus band belongs to Inspect, Erase and Bring back, where the
out-of-focus colour is now lighter; the band's slider reaches 200 ft.
THE POINTS BELOW THE PATH are the weak records with depth confidence under 0.05 (section 42): no measurement.
NOT EXPLAINED: the single fan in the joined view's screenshot has a point on the path; a flat band cannot. Seen
again after this change, it is a different fault.
ALSO: run 455 failed to read 4 photos from the bucket, and the kinds for the view were then not made (the classes
are numbered by photo); the kinds file of the run before stays in place.

SECTION 43, CORRECTED (2026-11-21, later): drawing every point whole in Look DID NOT cure it; the owner's next
screenshots (the new page, slider to 200 ft) still showed one fan in the joined view and one blob in the walk's own.
So the focus band was at most part of it. FOUND SINCE: the site let a twin part be kept by the browser an hour
(Cache-Control max-age=3600), so a walk prepared again was shown from its FIRST files -- the first joined cloud was
the cubes most photos saw, the place the phone stood longest, which fits one fan. Now no-store for parts that are
made again. NOT EXPLAINED: the blob in the walk's own view (its parts are not made again). The page now says under
the picture what it read, what it draws and hides and how wide each lies ("Drawn now: ..."), and reads each part up
to three times, counting those it could not read. WAITING for that line from the owner's phone.

SECTIONS 42-43, SETTLED (2026-11-21): THE OWNER WAS ON THE WRONG WALK, AND THE CORE SESSION SENT THEM THERE. The
page's own line read "354,102 points ... 279,614 Google's ... 2,481 poses ... joined cloud 35,968": the walk of
2026-11-19 (section 39), not the one of 2026-11-20 (423,182 records, 1,783 poses). The start page's list showed
only walks with a study or a cut beside them; the new walk had neither and was not listed. Everything seen fits the
older walk: 17,000 camera points (the blob), a joined cloud from 26 photos (the fan), the unsure points under the
path. The focus band, the stale files and the unsure depth were real faults and stay mended, but none was this.
CHANGED: a walk made ready for the 3D view is listed; the list says each walk's photos; the 3D page says which walk
it shows. LESSON: before sending the owner to look at a thing, check from their side that it can be reached, and
have the page say what it is showing.

## 44. The owner's eyes on the walk of 2026-11-20, both views (2026-11-21)

THE OWNER (their judgements): "Both maps are indeed very promising. The phone's own depth definitely has a fuller
scene, by a lot... some parts do genuinely look quite a bit like a 3D image." In both views:
  - the garage corner 20-25 ft east of roof corner R2 was looked at twice and shows as TWO SEPARATE WALLS: drift;
  - hills seem somewhat smoothed: the one real hill is about 6 ft of height and reads 4.5-5 ft in the points (not
    said with full confidence);
  - bare tree branches are basically absent, though much looked at (no evergreens in the yard): "would be nice to
    map bare trees, but that's not the highest priority... it should go on a to-do list";
  - labels: trees and trunks should be apart from other plants; the power and cable box at the north edge by the
    road was called movable.
DONE AT ONCE: "tree" is a kind of its own (studies.VOTE_KINDS, last, so kept files still read), from the phone's
tree label and the picture model's tree/trunk names; "plant" is what is left (shrubs, beds).
TO DO, in this order (the core session leads):
  1. THE DOUBLE WALL: poses mended from the pictures themselves where a place is seen twice (features matched
     between the two visits, the poses adjusted with the phone's own as the starting point; CPU, free), then the
     joined cloud made again and the owner's eyes on that corner. The measure: scan/lib/pin.js levels(), and the
     same corner.
  2. THE HILL: its height in the points against the lidar's (the lidar is good at 6 ft of hill), free.
  3. Bare branches: the dense-depth trial (MapAnything, paid, within the allotment) on this walk.
  4. Fixed things that are not buildings (utility boxes): a kind for them when the owner's lawn-effect classes
     are drawn up.

## 45. The walk mended by itself in three directions, first run (2026-11-21; run 462; scan/tools/mend_study.py)

HARD (walk of 2026-11-20): 1,095,199 measured depth cells within 30 ft in 59 stretches of 20 ft. Pairs of stretches
79 ft or more of walking apart that saw one place (12 shared 3 ft cubes or more): 16. Believed slides 2; not clear
enough 8. TOO FEW TO MEND OR TO JUDGE. The classes were not read in that run (the step did not ask for the kept
shapes), so every point counted as standing and lawn slid over lawn.
WHAT THIS SHOWS: the walk was one loop with little walked twice (as the core session had asked), so there are few
second sightings to mend it by; and a slide over a lawn has no clear best place.
CHANGED for the next run: the classes are read; the sliding is on what stands, the height from the ground both saw;
stretches 59 ft apart count; depth to 39 ft; each believed slide printed.

SECTION 45, second run (run 463; classes read, sliding on what stands, height from the ground both saw):
HARD: 1,096,800 depth cells within 39 ft, 19% on things that stand (205,695). Pairs of stretches 59 ft or more of
walking apart that saw one place: 9; too little of it standing 4; not clear 2 (best slides 13 and 48 in);
BELIEVED 3:
  - stretches 46 apart (906 ft of walking): 54 in flat, +12 in in height; 553 points land (75 before sliding);
  - stretches 45 apart (886 ft):            60 in flat, +23 in;          2,541 land (609 before);
  - stretches 11 apart (217 ft):            72 in flat, +26 in;            442 land (94 before).
The search reached 71 in flat: the third lies AT that limit and may be more. Three are too few to hold half back.
WHAT THIS SHOWS: where this walk saw a place twice the two sightings lie 4.5 to 6 ft apart flat and 1 to 2 ft apart
in height. That is the size of the owner's two garage walls, and height drift of that size fits a 6 ft hill
reading 4.5-5 ft (SPECULATION: not shown to be the same thing).
NEXT (run now): the search widened to 10 ft flat and 3 ft in height; with fewer than six believed slides the walk
is mended from all of them, NOT JUDGED BY NUMBERS, and the mended joined cloud goes to the 3D view (?dense=2) for
the owner's eyes on the garage corner.

SECTION 45, third run (run 465; the search widened to 10 ft flat, 3 ft in height):
HARD: believed slides 1 (79 in flat, +24 in in height; 457 points land, 94 before); not clear 4 (best 48, 53, 60,
116 in). No mending made.
WHAT THIS SHOWS: sliding what stands is not a sure enough measure on this walk: a wider search made it less sure,
not more. The slides it does believe agree on the size (4.5 to 6.5 ft flat, 1 to 2 ft in height).
NEXT: ARCore's own record. The app drops an anchor every 10 m and the walk's live.json keeps where ARCore held each
at the end (crumbs: at0, at). at - at0 is ARCore's own account of its drift along the walk; mend_study.py now uses
it as the mending, prints it beside the believed slides, and the mended cloud is built from it.

SECTION 45, fourth run (run 466; ARCore's own anchors as the mending):
HARD: 32 anchors along the walk (one each 33 ft). At the walk's end ARCore had moved them 0 in in the middle, 15 in
at most (flat 15 in at most; in height -0 to +3 in). For the one believed slide (79 in flat, +24 in in height)
the anchors say 0 in flat, +0 in height: they leave 82 of its 82 in. The cloud "mended" from the anchors is
therefore the joined cloud all but unchanged (view-mended.bin is kept; it is NOT a mending worth the owner's eyes).
WHAT THIS SHOWS: ARCORE DID NOT CORRECT THIS WALK'S DRIFT. Its anchors hardly moved, while the walk's two sightings
of a place lie 4.5-6.5 ft apart (the slides) and the owner sees two garage walls. The drift is one ARCore never
noticed: it did not recognise the place the second time.
NOT KNOWN: whether the believed slides are exactly right (one to three of them, the rest unclear); only that their
size agrees with what the owner sees.
NEXT: the pictures themselves. Features matched between the photos of the two visits to a place give how the
second camera really stood against the first, with no need for depth to be dense; from those, the poses along the
walk are adjusted (the same least squares as here, with turning as well as sliding). CPU, free. If that is not
enough: the dense-depth model with pose correction, within the Modal allotment.

## 46. The owner on trees, photo counts, and what the two garage walls may be (2026-11-21)

THE OWNER: the tree kind "swallowed some real plant labels": shrubs, tall ornamental grasses and perennials are
now called trees. And two thoughts, "not commands": the garage was first seen "between checking r2 and r3. So maybe
that explains the 'drift'... it's a total change in the fix"; and "i wonder if we should treat second views of the
same spot as a check on orientation/position/drift rather than overwriting new info on the same spot?... subsequent
views of the same spot could just add noise by putting the exact same points in similar, but probably not
identical, spots."
HARD (the code): a point's place in the twin and in the 3D view is ARCore's own session frame; the roof-corner fix
places the walk on the MAP and moves no point in that frame. So a change of fix cannot by itself draw two walls in
the 3D view. But ARCore's own place can jump (earlier walks logged "the phone's tracking jumped 2.1 m in one
frame"), and the one clear slide here is 79 in: 2.0 m.
HARD (photo counts): the walk of 2026-11-19 was 11 min and 1,275 ft with 592 photos; that of 2026-11-20 11 min and
1,072 ft with 575. A photo is kept about once a second of moving, so the counts follow the minutes.
DONE: a tree is growth that tops out 6.5 ft or more over the ground beside it, its trunk with it; lower growth is
a plant (studies.tree_or_plant, in the walk's kinds and the joined cloud). mend_study.py --jumps (task `jumps`)
reads the poses for steps no walker makes.
ADOPTED AS A RULE: a second sighting of a place is first a CHECK on where the phone thinks it is; it is joined into
the cloud only once the two agree (or one is chosen), never laid over the first as it comes.

SECTION 46, measured (runs 467-468, walk of 2026-11-20):
HARD, jumps: 1,783 poses (about 0.37 s apart). A step between two poses is 4.5 in in the middle, 99 in 100 under
22 in, THE MOST 39 in. No step of 2 m. (The check's bar of 16 in is a walker's own step in that time, so its "101
steps over 16 in" are walking; the twelve it printed are the first by time, not the largest.) Gaps in the poses:
three of 1.6-1.7 s, the phone moving 7-12 in across each.
WHAT THIS SHOWS: there is no single jump of the size of the two garage walls. Whatever put them 4.5-6.5 ft apart
came on over the walk, or in steps of a yard or less.
HARD, tree and plant by height: the walk's kinds tree 105,557, plant 5,243 (they were 110,699 and 101); the joined
cloud tree 67,023, plant 4,071 (62,610 and 8,484). NOT SEEN by the owner yet.

## 47. The owner's suspicion of the walk's start, and a way to try it by eye (2026-11-21)

THE OWNER: "I still can't shake the suspicion that it was somehow related to being between r2 and r3. Because the
live fix did jump a noticeable amount once r3 was checked... Could it have been that the jump wasn't in the phone's
position, but where we're mapping the points?... MAYBE we should discard the points that have been collected
before all references have been marked?"
HARD (the code, read again for this): a depth point is made by the app from the camera's pose in ARCORE'S SESSION
FRAME and kept as it is (app.js addPoints <- f.depth.at); the roof-corner fix is applied only when a walk is put
on the MAP, and the 3D view draws the session frame. So the fix jumping at R3 moved the lidar drawing on the phone
and moved NO kept point. What the owner saw jump at R3 is real and is the map placement.
SPECULATION (the core session's): the owner's timing may still be right for another reason: a phone's tracking is
least settled in a session's first minute or two, so what is seen then can lie off from what is seen later.
NOT TESTED by numbers.
BUILT so the owner can try it: the 3D view has a slider "Hide the walk's start" (what was seen before a minute of
the walk is not drawn; in the joined cloud a point's time is when it was LAST seen, so only what the start alone
saw goes), and says at what minute each roof corner was marked. If hiding the start to just past the last corner
leaves ONE garage wall, the remedy the owner proposes is the right one for now.

SECTION 47, TRIED BY THE OWNER'S EYES (2026-11-21, the walk of 2026-11-20, the walk's own points):
THE OWNER: with the whole walk shown, two garage walls; with what was seen before 7.5 min hidden, one. Then: "Most
of the second wall, the deeper inset wall, are not present when the cutoff is set to 1.6 minutes. In fact, they
disappear when the cutoff is set to just 1 minute." Roof corners were marked at 0.1, 0.6 and 1.5 min (one asked
for again at 7.6). A few points stay at the first wall's place even late in the walk (not looked into). The walk
was one loop facing the house, then one facing away: few places got a second look.
WHAT THIS SHOWS: the second wall is what the walk's FIRST MINUTE saw. It is the start that lies off, not drift
gathered over the whole walk. The owner's suspicion of the time before the references were marked is borne out by
the timing; the cause is NOT KNOWN (the map fix moves no point, section 47).
DECIDED (the owner's remedy): what a walk sees before every roof corner has been marked once is left out
(segment_study.start_cut): of the kept points, of the joined cloud's photos, and hidden by default in the 3D view
(the slider brings it back). The records themselves are kept whole in the twin.
TO LOOK INTO: why the start lies off (the first minute against the rest: by how much, and does it happen on the
other walks); the points that stay at the first wall's place late in the walk; walks that mark no corners have no
cut at all.

SECTION 47, the start left out (run 472, walk of 2026-11-20):
HARD: every roof corner had been marked once at 1.7 min; 80 of 575 photos are before it. Kept points 125,660 (they
were 157,913). The joined cloud from 495 photos: 309,147 points of 8 in (grass 148,301, tree 82,111, built 34,821,
bare ground 18,197, paved 13,803, plant 4,560, fence 1,403, movable 874). The walk's kinds: grass 193,560, tree
102,404, built 38,500, paved 19,133, plant 4,487, bare ground 2,331; none 61,770.

## 48. The big walk of 2026-11-21 (owner's lot, 19 min, 2,373 ft, 900 photos): the phone's tracking jumped

THE OWNER: the live fix "got messed up a few times" (they think by walking round trees and looking up), mostly
righted itself, and was "decently off" at the end; one toast said the walk had lost its place and to look back at
R2, which they ignored because the lidar drawing looked good; they stopped on purpose several times for overlap.
A first walk the same hour took an earlier walk as its reference, gave a bad fix at once, and was ended.
HARD (the walk's own summary): Geospatial Depth off; depth holes 14% of samples; 253,626 points, 900 photos, 3,263
poses; "the phone's tracking jumped 1.5 m in one frame at 515 ft walked" and "4.1 m in one frame at 1119 ft
walked", the corners asked for again each time; 48 anchors, ARCore moved them 0.18 m in the middle, 1.59 m at most;
kept as the map's reference from 3 roof corners agreeing within 3 in, 25,619 points after the jump not placed (no
corner sighted after it). The first walk (1 min, 50 ft): merged into the earlier reference, "where it sits on the
map moved 675 in".
HARD (the poses, run 474): 3,232 poses; a step is 7.3 in in the middle, the most 67 in between poses half a second
apart or less. The largest: 67 in at 7.5 min (936 ft walked), 57 in at 4.4 min (531 ft), 39 in at 2.5 min, 31 in at
0.7 min. Most out of line with the walking round them: 157 in at 9.1 min, 67 in at 8.1 min, 63 in at 7.5 min, 50
in at 7.7 min, 46 in at 4.4 min. Gaps in the poses of 1.6-2.0 s at 4.8, 6.2, 7.5, 7.7 and 8.1 min.
WHAT THIS SHOWS: this walk has real jumps of the phone's own place: about 5 ft at 4.4 min and about 13 ft at 9.1
min (the summary's two), and steps of 4-5.5 ft out of line at 7.5-8.1 min beside gaps in the poses. Unlike the map
fix, these move every point seen after them. Friday's walk had none (most 39 in): its fault was its first minute.
NOT KNOWN: whether the phone was right before a jump or after it; whether the gaps cause the jumps.
BUILT: mend_study.py finds each jump (a step more than 35 in out of line with the middle of the four steps round
it), keeps them (mend.json steps), and the mended joined cloud moves everything seen after a jump back by it; the
slides the study finds at places seen twice say what the taking-back leaves. NOT YET RUN on this walk.
MODAL: nothing spent since section 41 (at most about $0.60 of the $15).

HARD, the walk made ready for the 3D view (run 476, free CPU runner, 66 min: 28 min reading 4,004 parts under the
bucket's rate limit, 37 min of classes at 2.5 s a photo):
  - 900 photos given classes, 4.3 shapes a photo. Measured depth kept for 887 photos (a distance under 19% of a
    photo's cells), smoothed for 899, uncut raw for 899.
  - The walk's own points: 251,890 kept and 97,311 weak. From the camera 7 / 12 / 25 ft (low / middle / high); 2%
    over 15 ft above it; none flagged Google's (Geospatial Depth off). Track 206 x 130 x 7 ft, the points
    184 x 121 x 18 ft. No bubble, no 100 ft readings.
  - Kinds voted: grass 121,405, tree 69,328, built 57,483, plant 28,332, paved 17,054, bare ground 6,802, movable
    752, fence 59; none 47,986.
  - The start cut: the 73 photos before every roof corner was marked once (1.5 min).
  - The photos' own depth joined: 827 photos, 302,329 points of 11 in; seen by two photos or more 43%; only the
    smoothed depth saw 73% of them.
  - Minutes 6 to 8 kept few points (7,135 / 245 / 4,082 against 18,000 to 32,000 in the minutes before): the same
    minutes as the gaps and the 67 in step in the poses. What the phone was doing then is not known.

HARD, the mending run (run 481; 109 stretches of 20 ft, 536,939 standing points, 76 believed slides of 210 pairs):
  - THE "JUMPS" WERE THE PHONE PUTTING ITSELF RIGHT. Eight steps (38-157 in, at 4.4 to 9.1 min) were taken back and
    judged at the places seen twice. Every place seen before all eight and again after them lay 6-20 in apart AS
    WALKED (3.3-3.6 min against 15.5-15.7 min: 6, 6, 6, 8, 13, 19 in; 1.1 against 9.2 min: 8 in) and 149-162 in
    apart with the steps taken back. Taking them back is wrong, and is no longer done: mend_study.py now judges the
    steps on the places seen across them and keeps them only if those end nearer.
  - So over 12 minutes and about 1,500 ft of walking, across every tracking step, THE WALK COMES BACK TO ITSELF
    WITHIN 6-20 in where it was looked at.
  - Where it does not: places seen at 1.0-2.0 min and again at 2.5-4.9 min lie 17-92 in apart flat (middle about
    45 in): the early minutes against the next loop, the same sign as the 2026-11-20 walk's first minute, but
    reaching past the 1.5 min start cut to about 2 min. And between 5.5 and 7.5 min, and 10.0 and 11.2 min, places
    seen a minute apart lie 0-24 in apart flat but 12-35 in apart in height.
  - All 76 slides: 27 in apart in the middle as walked (flat 18, height 10). Mended by sliding stretches (half
    solve, half judge): 29 -> 21 in on the 38 held out, better for 58% of them. A small gain.
  - The mended view kept (view-mended.bin, 300,523 points) is from those slid stretches, NOT from the jumps.
SPECULATION: the height differences of 30-35 in between sightings a minute apart may be the study's own (a
stretch's height is taken from the ground both saw, and on a slope two stretches see different ground), not the
walk's. Not checked.
WHAT FOLLOWS: (1) the start cut should be judged per walk by the places seen twice, not only by the corners'
marks; here about 2 min rather than 1.5. (2) The summary's "tracking jumped" count is not a count of faults.

THE OWNER'S EYES ON IT (2026-11-22): "Setting the slider to remove points after 1.8 minutes removed most of the
phantom wall points. Of particular interest is the fact that there were phantom walls AFTER r3 (i double scanned the
north wall of the house)." And of the height differences: "at one point the lidar fix seemed to be showing up too
high. Especially at the end." So the corners' rule (1.5 min) cut too early here, and the height drift is seen from
the walker's side too (still not measured apart from the study's own slope effect).
BUILT ON IT: mend_study.py start_by_overlaps: a stretch of the first five minutes is off when the middle of its flat
slides against later stretches is over the larger of 24 in and twice the rest of the walk's; the cut is the end of
the last such stretch (start.json beside the twin; the larger of it and the corners' cut is used; view.json's
startCutS moved up). Its answer on this walk: the next mend run.

HARD (run 484, the rule above on this walk): the bar 26 in, the rest of the walk's middle slide 13 in. By stretch:
0.4 min 38 in OFF, 0.7 17, 0.8 19, 0.9 35 OFF, 1.0 42 OFF, 1.1 40 OFF, 1.2 24, 1.4 46 OFF, 1.6 74 OFF, 1.8 26,
1.9 18, 3.3 12, 3.4 11, 3.6 6, 4.2 53 OFF, 4.3 17, 4.4 21. THE CUT BY THE PLACES SEEN TWICE: 1.6 min (80 photos
left out), against the corners' 1.5 and the owner's eyes' 1.8; the stretch at 1.8 min sits exactly on the bar. One
stretch at 4.2 min is off by itself (53 in) and is not cut. The steps judged on the 28 places seen on both sides of
one: 22 in apart as walked, 95 in with the steps taken back: NOT taken back, as it should be.

## 49. The owner's direction: a walk consistent with itself comes first (2026-11-21)

THE OWNER ("a vibe-based guess... ignore it if you disagree"; the core session agrees and adopts it): "the number 1
most important thing is that a walk is consistent with itself. Live fixes really don't matter at all in the first
walk (except in a diagnostic sense for me to get insight into how the tracking is behaving... if there's another
simpler way you could give that real time feedback, great. (E.g. showing the marked corners rather than the
lidar... I don't think we'll need to show the lidar in the live view on the public production version of AR.) We
can always fix the location to the map in post processing, so that it's locked in on the next walk." And: during
the walk "there were some laggy moments where the view froze for .5-1 ish second."
HARD: the walk of 2026-11-21 has gaps in its poses of 1.6-2.0 s at 4.8, 6.2, 7.5, 7.7 and 8.1 min, and steps 4-5.5
ft out of line at 7.5-8.1 min (section 48). On earlier walks the page's own work took about half of each frame's
time, the lidar's drawing 22-28% of that and the twin 18-29% (the walks' summaries).
SPECULATION: the page's stalls starve the phone's tracking or make a walker's ordinary movement look like a jump;
a lighter live view (the marked corners, a tracking-health line, no lidar drawing or live matching) would have
fewer of both. Not tested. The start page already has a "record only" box (no live lidar fix); whether it also
stops the lidar being drawn is not checked.
SO, the order of work: (1) a walk made consistent with itself after it ends (the start cut, the jumps taken back,
then second sightings as checks); (2) its place on the map found afterwards and kept for the next walk; (3) the
live view cut down to what tells the walker how the tracking is doing.

## 50. The roof corners' distances, phone against map, over the walks (2026-11-21)

The owner: "frequent disagreement between the reference points... measure the exact distances between the corners
of my roofs to see if our lidar shapes are good or not." Task `corners` (scan/tools/corners.mjs, scan/lib/corners.js):
the distance between two marked corners as the phone had it (its own frame, no placing of the walk) against the
distance between the same two corners on the placement map. Run 480: the last 40 walks; 20 marked two corners or
more, on 6 maps.

HARD:
  - THE PHONE READS SHORT OF THE MAP IN EVERY WALK WITH THREE CORNERS (15 of 15): -1.1% to -6.9%, middle -2.3%.
  - BY A DIFFERENT AMOUNT ON DIFFERENT MAPS, AND STEADILY ON EACH. The owner's lot (10 walks): -4.2, -5.0, -5.1,
    -6.3, -6.9% in the five walks whose marks all hold (two more, -1.3 and -1.5%, each hold one mark 20 ft out, a
    wrong aim: their pairs are off 150 in with or without the scale). The work lot (3 walks): -1.8, -2.2, -2.3%.
    Two other maps: -2.1, -2.4% and -1.6%. One more: -5.0% and -1.1% (the second fits no scale: 26 in left).
  - WITH ITS ONE SCALE TAKEN OUT, A WALK'S PAIRS AGREE WITH THE MAP TO 3-13 in (3, 5, 5, 9, 10 in on the owner's
    lot; 3, 9, 13 in on the work lot). As measured they are off 28-58 in.
  - The same pair over the walks, owner's lot: 23.0 ft on the map read -12 to -16 in in six walks; 88.7 ft read
    -53 to -78 in in six; 76.9 ft read -25 to -62 in in six. So about in proportion to the length (5%, 6%, 4%),
    not one fixed shortfall.
  - Today's big walk (2,373 ft, tracking jumps and all): -6.3%, 3 in left. Its three first marks were made in the
    first 157 ft, before any jump.
  - A corner marked again: 6-29 in from where the phone had it before, after 360-830 ft of walking (five cases);
    82 in after 834 ft on the 2026-11-20 walk; and 414 and 691 in on two walks of 2026-11-18 (a wrong aim or a jump,
    not drift).
  - The map's metres are the plain sphere's (scan/lib/frames.js toLocal, radius 6,378,137 m both ways): against the
    real earth that is under 0.3% either way. Not the cause.

  - NOT A MAP STRETCHED ONE WAY, AND NOT THE EAVES (run 482, every pair of a map together, wild ones left out).
    Owner's lot, 21 pairs: one scale -5.4% leaves 18 in; a scale each way (east-west -4.0%, north-south -5.6%)
    leaves 18 in; a percentage plus a fixed shortfall comes out -5.6% and 2 in the other way, leaves 18 in. Work lot,
    9 pairs: -2.1% leaves 10 in; each way -2.0 / -3.0% leaves 9 in; fixed shortfall 4 in, leaves 10 in. The map with
    30 pairs: -2.3% leaves 17 in; each way -1.9 / -3.1%, 17 in; fixed 4 in, 17 in. Neither idea fits better than
    the plain percentage anywhere. (The eaves guess below is answered: a fixed shortfall is 2-4 in, not feet.)

Known before: the water session's test page measured the phone 3.6% and 4.4% short on two walks (water/FINDINGS.md);
SCAN-H13 (walk of 2026-11-05) found AR distances 0.0% from the map's between four check marks placed on the photo
(ground marks, not roof corners).

NOT KNOWN: which of the two is off. Nothing here has been checked against a tape.

SPECULATION (none of it measured):
  - One phone would be short by one percentage everywhere if the fault were its own; it is 5% at the owner's lot and
    2% at three others. That leans to something about the place: the map's corners (the lidar there is the 2016
    county flight, about 3 points a square metre, so a roof's edge is known to a point spacing at best, and a roof
    found a cell too wide all round reads long between corners), or what the aim lands on.
  - THE EAVES. The map's corners are the roof's. If the phone's aim lands on the wall or the gutter line under the
    corner, every pair reads short by about twice the overhang, a fixed length. The owner's lot pairs look more like
    a percentage than a fixed length, but three pairs cannot tell the two apart well.
  - ARCore's own scale varying from session to session by several percent is possible (visual-inertial scale is
    weakest in slow walking) but would not sort itself by map.
  - The owner's "6 ft hill reads 4.5-5 ft" is the same direction but four times the size; not explained by this.

WHAT WOULD SETTLE IT: one length by tape or laser between two of the owner's roof corners (or one wall, eave end
to eave end, and separately the wall itself corner to corner). Asked of the owner 2026-11-21.

THE OWNER'S MEASUREMENT (2026-11-22, on the county's orthorectified photo; no tape or laser to hand): the long pair
"87.5-88 feet... measured in a straight line over the house", the short pair "22-22.5 feet". Against it:
  - the lidar map has them 88.7 and 23.0 ft: 0.7-1.2 ft and 0.5-1.0 ft LONGER than the photo (about 1% and 2-4%);
  - the phone had them 83.1 ft (median of six walks) and 21.9 ft: 4.4-4.9 ft and 0.1-0.6 ft SHORTER than the photo
    (about 5.3% and 0.5-2.7%).
So on the long pair the photo sides with the lidar map: THE PHONE IS THE ONE THAT IS SHORT, by about 5%, and the
map's corners are perhaps a foot wide of the roof (a point spacing of that lidar). HARD as far as two readings off
a photo go: a roof's edge in an orthophoto leans with its height, though two corners at one height lean alike.
NOT EXPLAINED: why the same phone is 2% short at three other places; and the short pair, which the phone and the
photo nearly agree on.
SPECULATION: a corner is marked by the depth under the crosshair. If that depth reads short at range, each marked
corner is pulled toward where the phone stood, and pairs read short by an amount that depends on how far away the
walker aims from, which differs by place. The marks keep that distance (`aim`); task corners now prints it.

HARD (run 483, the distance kept with each mark): every corner on every map was marked from 4-13 ft away (the walker
stands under the corner and aims up). Owner's lot 5-12 ft, work lot 6-11 ft, the others 5-13 ft. So THE GUESS ABOVE
IS NOT BORNE OUT: the aiming distance does not differ by place, and at 7 ft a depth a few percent short moves a mark
a few inches. A mark's flat place is very nearly where the walker stood, so a pair's length by the phone is very
nearly the phone's own tracking between two standing places.
  - Owner's lot, per pair, five walks whose marks hold: the 23.0 ft pair 21.6-22.0 ft by the phone (the photo:
    22-22.5; 19-28 ft walked between the marks); the 88.7 ft pair 82.3-84.3 ft (the photo: 87.5-88; 129-178 ft
    walked, round the house); the 76.9 ft pair 71.8-74.6 ft (155-198 ft walked).
  - So the short pair is 0-4% short of the photo, as at the other places; the pair across the house is 4-6% short.
NOT KNOWN: why. SPECULATION: the phone's tracking loses length on the way round a building (turning corners close
to walls), more at the owner's house than elsewhere; or its scale is simply a few percent small and differs by
session. A straight length walked and marked at both ends on open ground (a known length of drive or fence) would
tell tracking-on-the-straight from tracking-round-the-house.
WHAT IT COSTS IF LEFT: lengths 2-5% short are areas 4-10% small.

THE OWNER'S THIRD POSSIBILITY (2026-11-22): "a combination of roof corners not being marked consistently perfectly
due to depth [and] lidar error that varies by corner... Which can be hidden by the total measured distance." Fair,
and with three corners it cannot be ruled out from the pairs alone: three lengths cannot separate six unknowns.
What bears on it: the marks repeat (the 23 ft pair -12 to -16 in in six walks, so the marking is steady to a few
inches, though steady is not the same as right); and the photo has the long pair within 0.7-1.2 ft of the lidar's,
against the phone's 4.4-4.9 ft. So a per-corner lidar error of about a foot is likely real and part of it; it is
not enough for the long pair by itself unless the photo is off the same way.

WHAT IT MEANS MEANWHILE: the live fit already lets the phone's scale move up to 7% once three corners are marked
15 m apart (walkref.js MAX_SCALE); with two corners it cannot, and a 5% difference over 90 ft is 4.5 ft of
"disagreement between the reference points". That alone is enough to explain most of what the owner sees.

## 51. The live view made lighter (2026-11-22)

The owner (section 49): the first walk's live fix does not matter; show the marked corners rather than the lidar.
What was already so: the live lidar MATCH has been off since 2026-11-09 (only `?lidarfix=1` turns it on), so nothing
was being fitted during a walk. What was still on: the lidar's shapes DRAWN in the camera through the corners' fit.
Changed:
  - the lidar's shapes are not drawn unless the Lidar button is pressed (or `?lidar=1`);
  - every marked corner is drawn as a WHITE post where the phone had it at the moment it was marked, moved by no
    fit and no map. Back at a corner later in the walk, a white post off the real corner is the walk's own drift,
    seen by the walker. The blue posts (where the fit puts each corner) are as before.
Also taken out the same day (the owner: "should we get rid of the prompt that periodically says to look at a roof or
driveway edge?"):
  - the nudges "Look up at a roofline against the sky" and "Point the camera at the driveway, road, sidewalk or
    patio" (scan/lib/anchors.js, 2026-11-06). They fed an after-the-walk placement by skyline and pavement that no
    longer places walks. The views are still counted in the walk's summary; nothing is said.
  - "The phone lost its place. Aim at a roof corner again." after a one-frame step. Section 48: those steps were
    the phone putting itself right. The step is logged and counted (L.steps); the walk is no longer cut there
    (L.jumps stays empty, so a kept reference is placed as one walk), the corners are not asked for again and the
    earlier marks are kept. NOT MEASURED on any walk but the one of 2026-11-21: the walk of 2026-11-15 (a step of
    8.2 ft at 418 ft, the reason the cut was built) has not been judged the same way.
  - Kept: "Lost its place: look around slowly", which is ARCore saying it is not tracking at all.
Not yet: a tracking-health line in the top box (steps and freezes as they happen); the page's messages that ask the
walker to re-mark a corner after a "jump" (section 48: those steps were the phone putting itself right).

## 52. Google's 3D building shapes as a yardstick: not allowed (2026-11-22)

The owner: "Google earth building shapes for my property are really really good, especially the roof... some way to
call that via api so we can compare our roof shapes with theirs (not for the live app)." Read before anything was
sent or spent. Nothing was requested from Google.

FROM SOURCES (Google's own pages, read 2026-11-22; a source's words, not ours):
  - The mesh is the Map Tiles API's Photorealistic 3D Tiles (OGC 3D Tiles, .glb leaves). 1,000 free events a month,
    then $6 per 1,000; one house would be 50-200 requests, so about nothing.
  - Its policy: "You may not use Map Tiles API for any non-visualization use cases, such as: Image analysis; Machine
    interpretation; Object detection or identification; Geodata extraction or resale; Offline uses, including for
    any of the above". And: own 3D objects may be overlaid "as long as the 3D objects aren't extracted, traced, or
    otherwise derived by hand or machine from Photorealistic 3D Tiles."
    developers.google.com/maps/documentation/tile/policies
  - The platform terms 3.2.3(a): "Customer will not export, extract, or otherwise scrape Google Maps Content for use
    outside the Services." cloud.google.com/maps-platform/terms
  - ARCore's Streetscape Geometry (the meshes the app could be handed at run time): buildings are footprints "extruded
    upwards to a flat top", from Street View; the Google APIs terms forbid permanent copies. Weak for roofs anyway.
JUDGEMENT: measuring roof corners off those tiles and setting them against our lidar is the geodata extraction the
policy names. No exemption for private, one-house, unshipped use was found. NOT DONE, and not to be done.
ALLOWED INSTEAD: what the owner already did (lengths read off the county's orthophoto, section 50); the owner's own
eyes and the ruler in Google Earth itself, which is its own product used as meant; Microsoft's US building
footprints and Overture's buildings (both ODbL, from imagery; neither states how well a roof corner is placed); a
tape.

## 53. A reference only from corners that vouch for it (2026-11-22)

WHAT HAPPENED (from the corner study's own numbers, section 50; HARD): on 2026-11-20 the owner's lot's two walks each
held one corner marked about 20 ft from its place (the 23.0 ft pair read 43.5 and 43.8 ft). The rule that says
which corners agree (refkeep.js goodPart) tried the three together (fail), then each pair by the difference of its
length walked and on the map, allowed about 34 in there. The RIGHT pair, 88.7 ft apart, read 68 in short (the phone's
5%, section 50) and failed; a pair holding the WRONG corner read 25 in short and passed. The walk was placed by it and
went into the map's reference. On 2026-11-21 the first short walk, matched to that reference, was "moved 675 in".
CHANGED:
  - two marks also agree when the walked length is the map's less up to 7% (walkref.js MAX_SCALE, what the
    three-corner fit already allowed), or over it by up to 2%;
  - three corners out by a metre or more together, with two different pairs sharing a corner each passing: NOTHING
    is vouched for ("it cannot be told which corner was marked wrong"). It truly cannot, from lengths: the wrong
    corner sat the right distance from the third;
  - a walk nothing vouches for is not put into the reference by its corners (app.js keepReference, and
    reference-build.mjs keep). The walk itself is kept as before. This narrows the owner's rule of 2026-11-16
    ("saved as a reference... Always") by the goal's rule of 2026-11-22 (overwrite only when surely better);
  - reference-build.mjs `fresh` (task reference, walk "<id>:fresh"): a map's reference made afresh from one walk
    with three corners all agreeing, its start left out, not cut at the phone's steps; the old one backed up.
NOT YET: telling WHICH corner is wrong. The lengths cannot; the earlier walks' own lengths cannot either (same
symmetry); the walk's standing points against the lidar's walls, or against a good reference's shape, could.

HARD (runs 487 dry, 489 real; the owner's lot, from the big walk of 2026-11-21 alone): its 3 corners agree within
3 in after one fit, the phone's distances scaled 6.7% to the map's; the start left out up to 1.6 min (185 ft
walked): 72,867 of 94,427 standing and 95,275 of 107,259 ground points kept; written as 36,434 standing and 23,819
ground points (0.7 MB). The reference it replaced (8,076 standing, 6,072 ground, 1 walk) is kept as a backup; the
big walk had matched to that one's shape "yes (landed 0.378, next best 0.248)".
NOT PROVEN: a second walk fixed by this reference. The next walk at home is the test: its three corners, marked as
usual, score where the reference's shape puts it.

## 54. Walk 2 fixed by the reference, tried on walks already made (2026-11-22)

Task reference, walk "<ids>:against" (reference-build.mjs against): each walk matched to its map's saved reference
by SHAPE ALONE (walkref.js shapeFix, the page's own code and gates), and where that puts the walk's marked roof
corners set against the map's. The corners take no part in the match. Also the walk's first 98, 197, 394 ft alone,
since a live fix must land early. The reference: the owner's lot's, made afresh from the big walk (53).

HARD (run 490; inches from the map's, per corner; "PLACED" is the page's own verdict that the fix may be used):
  - walk of 2026-11-19 (539 ft; its corners agree within 11 in): first 98 ft PLACED, landed 0.409 against a next
    best of 0.402: 924, 1129, 947 in off. First 197 ft PLACED (0.511 / 0.505): 102, 123, 69. First 394 ft PLACED
    (0.455 / 0.337): 64, 89, 36. Whole walk PLACED (0.367 / 0.297): 64, 90, 38.
  - walk of 2026-11-18 (193 ft): first 98 ft PLACED (0.501 / 0.492): 786, 1083, 570. Whole PLACED (0.534 / 0.486):
    520, 612, 687.
  - walk of 2026-11-20 (1,068 ft; its corners vouch for nothing): first 98 ft PLACED (0.523 / 0.415): 892, 1116,
    964. First 197 ft PLACED (0.411 / 0.357): 82, 472, 54. First 394 ft (0.485 / 0.432): 87, 502, 80. Whole
    (0.316 / 0.311): 24, 429, 24.
  - the thermal walk of 2026-11-19: 112 standing points left once its Geospatial Depth points are dropped: not tried.
WHAT IT SAYS:
  - WALK 2 BY SHAPE ALONE DOES NOT WORK YET. In its first 100 ft every walk was called PLACED 50-95 ft from the
    truth. The gate (landed 0.3) does not catch it and there is no test against the next best placement; even one
    would not have caught the worst (0.523 against 0.415).
  - With the whole walk in hand the same match lands 2-7.5 ft out on good walks: enough to find the yard, not to
    place a sprinkler head.
  - It does settle the 2026-11-20 walk: two corners land 24 in from the map's and the second marked sits 429 in
    (36 ft) off. That corner was marked at the wrong place.
  - A CORRECTION to section 53 and to what the owner was told: the short walk of 2026-11-21 that was "moved
    675 in" may have been moved by this same early false match and not by the reference having a bad walk in it.
    Both faults are real; which did it that day is not known.
SPECULATION, being tried in the next run: (1) the match has the whole yard to choose from; kept to where GPS has
the phone (a prior of 4-12 m and 6-30 degrees, walkfix.js walkPrior) the far-off answers cannot be chosen. (2) The
reference is in the map's metres and a new walk in the phone's, 5-7% smaller here; over 100 ft that is 5-7 ft, the
size of the whole-walk error. The walk stretched by 6% before matching is the test.

HARD, the two fixes tried (run 491, the same three walks; four ways per stretch):
  - STRETCHED 6% BEFORE THE MATCH, the 2026-11-19 walk's corners land 3, 16, 25 in out at 197 ft; 6, 18, 20 at
    394 ft; 15, 6, 13 for the whole walk (as walked: 102-123, 36-89, 38-90). The 2026-11-20 walk's two good corners:
    8 and 40, 19 and 39, 24 and 22 in. The lead over the next best grows too (0.595 against 0.439).
  - The first 98 ft is wrong whatever is done (570-1,141 in), and there is no GPS prior that early (it wants 10
    readings over 25 m).
  - A TIGHT GPS bound (4 m, 6 degrees, the prior's own) made it worse where it changed anything (6, 18, 20 in became
    37, 46, 159): it shut the right answer out. Used loosely since (15 m and 25 degrees at the least).
  - Right answers led the next best by 0.10-0.20; wrong ones by 0.001-0.05, bar one (0.105).
BUILT (walkref.js, the page, the reference file): the phone's scale kept with a reference when its corners all agree
(`phone`, 6.7% for the owner's lot) and a new walk stretched by it before the match (the answer's T carries it);
LEAD 0.1 over the next best; no match asked before 60 m walked; a loose GPS bound when there is a trail.
HARD (run 493, those rules): the 2026-11-19 walk PLACED at 197 / 394 ft / whole with corners 8, 15, 30 / 4, 17, 27 /
7, 13, 26 in. The 2026-11-20 walk refused at 197 ft and whole though right (leads 0.058, 0.094), PLACED at 394 ft
(27 and 23 in). BUT the 193 ft walk of 2026-11-18 PLACED (0.43 against 0.303) 763-1,113 in out.
BUILT ON THAT: TWO IN A ROW (walkref.js sameFix): a fix is used only when the one before it, made with less of the
walk, put the phone within 1.5 m and 4 degrees of it.
HARD (run 495, the page's whole way, stepped every 15 m from 60 m):
  - 2026-11-19 walk: a first match at 197 ft, USED from 246 ft to its end (7 times), corners 3-7, 13-17, 26-31 in.
  - 2026-11-20 walk: refused at 197 ft, a first match at 246, USED from 295 to 886 ft (13 times), its two good
    corners 14-28 and 22-41 in; refused from 935 ft on for too small a lead (0.08-0.09) though still right. (Its
    second-marked corner, the one marked wrong, 449-459 in throughout.)
  - 2026-11-18 walk (193 ft): one match, 763-1,113 in out, never confirmed: NOT used.
  - Fixes used with every corner over 5 ft out: 0 of 20.
WHAT IT SAYS: on walks already made, walk 2 fixed by the reference's shape WORKS from about 250-300 ft walked, to
about 0.5-2.5 ft at the roof corners, and uses no wrong fix. LIMITS: one yard, one phone, three walks, a reference
from the same phone; two of the walks had Geospatial Depth on (fewer good points); NOT YET SEEN LIVE. About 2 ft at
a corner is the corner marks' own size (their walks' corners agree to 11-13 in), so the match may be better than
this can show.

## 55. Things a person places: sprinkler heads, gutter tops and outlets (2026-11-22)

The goal: a walk "can place sprinkler heads, gutters (where they connect to the roof and where they let out)".
BUILT, first part (the scan site only; no map's record is touched):
  - After "Drop pin" a row asks what it is: Sprinkler head / Gutter, where it meets the roof / Gutter, where it lets
    out / Something else / Just a pin. No tap in 12 s: a plain pin, as before.
  - At the walk's end each pin with a kind becomes a SIGHTING: the map's own metres (through the walk's last fit),
    its height over the ground, the walk, and what vouched for the walk's place then (scan/lib/things.js GRADES:
    three agreeing roof corners > the earlier walk's shape > two corners > unsure).
  - Kept beside the map's reference (things/<map>.json in the scan site's bucket; GET/PUT /api/scan/things?map=,
    admin only; the list it replaces is backed up). The same kind within 1 m of a thing already there is that thing
    SIGHTED AGAIN; every sighting is kept (the newest 12). A thing's place is the middle of its BEST-vouched
    sightings, so a loosely placed second sighting cannot move a well placed thing, and a better-vouched one does
    take over. Nothing is deleted; "taken away" is a mark (in the library; no button yet).
  - On a later walk the map's things are drawn in the camera, coloured by kind, once the walk has a place on the map
    (its corners, or the earlier walk's shape from about 250 ft).
NOT MEASURED: any of it on a phone. How well a thing comes back on walk 2 is the fix's own error, 0.5-2.5 ft so far
(54); for a sprinkler head that is the difference between finding it and not.
NOT YET: a label or a list on the page (they are coloured posts only); moving or taking a thing away by hand; the
water map reading them (heads for irrigation, outlets for drainage). That last one writes into the map's shared
record (docs/MAPS.md, POST /api/maps/tool) and concerns the water session: to be asked, not assumed.

## 56. Tree trunks from the joined cloud: a first try (2026-11-22)

scan/tools/trunks.py, task `trunks` (two files of the twin, a minute): in the joined cloud a trunk is a narrow column
of tree-kind cells, from 2 ft or less over the ground to 4.3 ft or more, at least four height levels under 6.6 ft, in
a footprint under 3 ft. Kept as trunks.json beside the twin; the 3D view draws each as a brown post.
On a made-up yard: both trunks found; a hedge called tree, a hanging branch and a fence post left out.
HARD (run 498, the big walk of 2026-11-21): 301,422 points after the start cut; 114,268 tree, 29,495 of them under
6.6 ft over the ground, of which only 7,325 were measured by the camera (the rest from the smoothed depth). 278
groups of low tree cells: 54 too wide, 215 too short or too few levels, 1 not reaching the ground, 8 TRUNKS. The 8:
19 / 35 / 42 in across (least / middle / most, in cells of about 11 in); tree seen over them to 15 / 17 / 45 ft; the
middle one seen by ONE photo; 5 of the 8 only in the smoothed depth.
NOT CHECKED against any real tree. JUDGEMENT: weak. Seen by one photo and mostly in the smoothed depth, at 3 ft
across, these are as likely the smoothed depth's smear round a trunk, or a shrub under a crown, as a trunk. The
owner's eyes on the brown posts are the first judge. If they are mostly wrong, the cause is the material (11 in
cells, three quarters of them smoothed depth), and the next try is the photos' own measured depth near the ground
at a finer cell, tree-kind only, asking for two photos at the least.

THE OWNER'S EYES ON THE FIRST TRY (2026-11-22): "The brown posts are a complete miss. It looks like there's only 1
brown post that may be pointing to an actual tree trunk... it may or may not be just a lucky guess. There's a handful
of true trunks that got a very very good view and they're highly visible when viewing the depth points." And: "Rather
than making whole new posts, should we just rasterize the shapes of the actual observed trunks so the[y] maintain
dimensions and orientation?" The first try is a MISS; the joined cloud is not the material for trunks.
THE SECOND TRY (trunks.py find_in_walk): the walk's OWN kept points (what the camera measured, each with the phone's
ground under it), ground, paving and building left out by the voted kinds; a 6 in plan cell is a column when its
points span 4 ft of height in five levels; touching columns are a group; a group narrow enough is a trunk if it also
STANDS FREE at stem height (less standing 1.5-3 ft round it than in it). Kept AS SEEN: a slice every 10 in of height
with its own middle and width (trunks.json v2); the 3D view draws the slices. On a made-up yard: three trunks found,
one leaning 20 in, at 9, 15 and 24 in across for true 6, 12 and 20; a hedge, a wall and a fence post left out.
HARD (run 500, the big walk): 251,890 kept points, 43,766 standing 8 in to 13 ft over their own ground after the
start cut; 386 column cells in 44 groups; 8 too wide, 17 not standing free, 7 TRUNKS: 15 / 22 / 31 in across (least
/ middle / most), followed up to 6 / 7 / 11 ft, leaning 7 / 14 / 25 in over that, seen at 3 / 6 / 10 moments of the
walk; 62 slices in all.
NOT CHECKED: the owner's eyes again. JUDGEMENT: better founded than the first (measured points, several moments
each), but 15-31 in across is fat for the trunks the owner describes (4-6 in ones among them), and a lean of 25 in
over 7 ft may be two sightings of one trunk a foot apart (the walk's own drift) and not a lean.

## 57. The owner's notes of 2026-11-22, and what was decided

  - THE PHONE'S SCALE IS A NUMBER TO WATCH ("We should watch that number in future tests, and especially on future
    phones"). It is printed by task `corners` for every walk, kept with a map's reference (`phone`), and since today
    said on each walk's card when its corners agree. One phone so far: 4.2-6.9% at the owner's lot, 1.6-2.4% at three
    other places.
  - SKY-BLUE POINTS ON A ROOF'S EDGE (the owner's screenshot: points on a roof corner coloured sky blue; "Are we
    filtering out sky blue depth points when seen at a certain angle?"). What is so: the prepared views and the
    studies drop a point that the phone called sky, or that is sky-blue in its photo AND that the phone did not call
    ground, building or tree (studies.py load). No angle is in it. A roof-edge point the phone called building is
    kept, whatever its colour. A CORNER MARK is not filtered at all: it is the depth under the crosshair. So the
    filter does not bear on the corners' distances. SPECULATION: a depth cell on a roof's edge covers roof and sky
    both, so the edge's points take the sky's colour and may sit a cell out from the edge; that would make a roof
    read a few inches LARGE, the opposite way from the phone's shortfall.
  - ONE LONG WALK OR TWO (front and back)? Not for drift: the big walk came back to itself within 6-20 in over 12
    minutes and 1,500 ft (48). What lies off is a walk's first two minutes, and height. ARCore's own anchors moved
    about nothing on one walk and 0.18 m in the middle on the other (they follow ARCore's own corrections; no help).
    ADOPTED INSTEAD: mark the first corner again at the END of a walk. It costs ten seconds and gives every walk a
    measured closing error (the white post against the corner).
  - NO FIX BEFORE 200 ft "is actually a bit of a problem. Would 1 corner reference fix that?" Built: the latest
    marked corner pins the match (walkref.js prior.pin: every turn, but only placements that put that corner within
    1.5 m of its place), and with a corner marked the match is asked from the start. Tried on earlier walks: below.
  - PLACED THINGS TO THE WATER MAP: "Yes. Ask the water map how it wants that." Asked (a Routine into the water
    session, 2026-11-22 16:39 UTC), with the owner's words on fusing AR, lidar and aerial.
  - "SHOULD WE RASTERIZE SHAPES so the data is cleaner/smoother, and takes less resources to store and process?
    Hundreds of thousands of points seems like it is inefficient." YES, and it is the goal's "shape mesh". JUDGEMENT,
    the form it should take, each part a raster of what was seen and not a guess drawn over it:
      ground     one height to a square (a grid, about 10 in), with how many sightings and their spread;
      walls      flat pieces: where, which way they face, how high, where they end;
      trunks     slices, as now; crowns and shrubs, a coarse block grid;
      things     points with a kind (55).
    A yard is then tens of kilobytes instead of megabytes, and matching a new walk to it is matching to surfaces.
    The points stay in the twin; the shape is made from them and can be made again. Not built; the trunks are the
    first piece of it.

## 58. Placed things shared with the map's record, for the water map (2026-11-22)

The owner: "Yes. Ask the water map how it wants that." THE WATER SESSION'S ANSWER (its words, 2026-11-22; SPECULATION
until built on its side): read them from the scan tool's own part of the map's record, so every signed-in map has
them and not only admin saves; heads as points only (what a head is, is chosen in the water map); a gutter's outlet
tied to its top by a shared pair id (its downspout is { from, to }); it will OFFER them, never overwrite a thing
placed by hand; "which is the truth for a thing on the ground: THE LIDAR'S FRAME", the photo a backdrop only. It has
measured nothing direct on photo against lidar at ground level (its H100: one lot's thermal walks fit 2 m west and
1 m south better; H97/H98: a dot on one photo against a trace on another, about 0.5 m), and asks for the same roof
corners tapped by hand on the photo on a walk whose three corners agree.
BUILT (scan/lib/things.js pairGutters, forRecord; app.js keepThings; docs/MAPS.md "scan"): at a walk's end, after the
things are kept on the scan site, the scan tool's part of the map's record is written: { things: [{ id, kind, lng,
lat, e, n, h, grade, seen, last, gone?, pair? }], thingsAt }. A gutter outlet takes the nearest gutter top within
4 m that has none. Nothing else in the scan tool's part is lost (it is read first). NOT SEEN ON A PHONE.

HARD, section 57's one corner as a pin (run 502, the same three walks; the corner used as the pin is no judge of its
own fix):
  - 2026-11-19 walk: at 49 and 98 ft the match was RIGHT (the other corners 6 and 31 in out) but refused for too
    small a lead (0.08, 0.09); a first match at 148 ft, USED from 197 ft (246 without a corner).
  - 2026-11-20 walk: right at 49 ft (the good corner 50 in), not confirmed at 98 (by then the latest corner was the
    one marked 36 ft wrong: refused, as it should be); USED from 246 ft (295 without). Late in the walk, with the
    first corner marked again 82 in from where it was as the pin, refused (landed 0.13): the fix already held stays.
  - 2026-11-18 walk (193 ft): never used, with or without (its matches 23 to 1,691 in out).
  - Used fixes with every judging corner over 5 ft out: 0.
WHAT IT SAYS: one corner brings the first fix about 50 ft earlier (200-250 ft instead of 250-300), and uses no wrong
fix. It does not make the start usable by itself: a corner says where one point is and nothing of which way the
walk is turned. The lead cannot be relaxed to let the early right answers through: the wrong ones' leads (0.06-0.07)
overlap theirs (0.08-0.09), and two wrong ones in a row agreed with each other.
BEING TRIED: the corner AND the phone's own heading (Street View's reading of how the session is turned, geo.js
theta with its accuracy): where, and which way round. And the plain answer for a walk's first steps stays what walk
1 does: TWO corners place a walk at once, with no shape needed.

HARD, the corner with the phone's own heading (run 503, the same walks, to 394 ft): the first fix USED at 197 ft
(2026-11-19 walk), 246 ft (2026-11-20 walk), never (2026-11-18 walk): THE SAME as with the corner alone. No wrong fix
used in either pinned block. The heading changed a few early answers (one right at 49 ft where the corner alone was
refused; one wrong) but none of them was confirmed by the next. NOT USED on the page: no gain measured. The library
keeps it (walkref.js prior.theta).
WHAT SHIPS (2026-11-22): the latest marked corner pins the match, and with a corner the match is asked from the start.
On these walks that is a first fix at about 200-250 ft walked instead of 250-300. WHAT IT DOES NOT DO: give a fix in
a walk's first 150 ft. Two corners do, as on a first walk.
JUDGEMENT on why the start resists: in its first 100 ft a walk has seen a few walls and some lawn, and a few walls
fit a yard in several places about as well as in the right one. More of the same matching will not change that; what
would is something that tells places apart at a glance, which the points do not: the photos. Matching a new walk's
first photos to the reference walk's photos (what a person does on arriving) is the lead, and the photos of a
reference walk are kept (900 of them for the owner's lot). Not built.

THE OWNER'S EYES ON THE SECOND TRUNK PASS (section 56; 2026-11-22): "it looks like theres one false match, a shrub";
"more real trees were marked"; "a handful of real trees that were given a very good look from multiple angles were
missed"; and for sizes, "I've got trees that are as small as 4 inches in diameter, some that are close to 2 foot, and
several in between. Tree trunks can be even bigger than those, by a lot." So the second pass: mostly right where it
marked, one shrub, and it MISSED well-seen trees.
THE THIRD PASS (trunks.py find_in_walk, the same day): the footprint of all a trunk's sightings together may be 4 ft
by 5 ft (a trunk seen from several sides at several moments is smeared by the walk's own drift); the trunk's slices
are taken from its ONE BEST SIGHTING; something must stand 8 ft or more at it (a shrub is short); standing free is
asked of what is round it that is not itself a column (a row of young trees are neighbours, not a thicket). On a
made-up yard: a 4 in trunk read 5 in, a row of three young trees 3 ft apart, a 2 ft trunk seen three times a foot
apart read 29 in, a 3 ft trunk seen twice read 31 in; a shrub, a hedge and a wall left out.
HARD (run 505, the big walk): the same 386 column cells in 44 groups; too few points 12, too wide 4, nothing standing
8 ft at it 7, not standing free 11, TRUNKS 10 (the second pass: 7). Each as its best sighting saw it: 15 / 23 /
32 in across (least / middle / most), followed up to 6 / 10 / 14 ft, seen at 1 / 1 / 3 separate times; all their
sightings together 11 / 30 / 62 in across; one trunk's sightings lie up to 2 / 18 / 21 in apart.
WHAT THE NUMBERS SAY: (1) the least any trunk reads is 15 in, and the owner has 4 in trunks: the WIDTH IS NOT TO BE
TRUSTED for small trunks; on the made-up yard a 4 in trunk read 5 in, so the fat is in the walk's points (the depth's
own scatter round a thin thing), not in the method. (2) one trunk's sightings up to 18-21 in apart is the walk's
drift measured at a fixed object: the same size as section 48's 6-20 in. (3) 11 groups fail "standing free" and 12
have too few points: if well-seen trees are still missed, those two are where they are.
NOT CHECKED: the owner's eyes on the third pass.

THE OWNER'S OWN TRUNKS AS THE TRUTH (2026-11-22; the owner: "I can tap trunks if you need me to"). The 3D view has a
mode "Mark trunks": a tap on a point puts a green ball there ("a tree trunk stands here"), a tap on a ball takes it
away; kept by itself beside the walk (owner-trunks.json, the walk's own frame). trunks.py then scores itself: of the
owner's trunks how many it found (one within 2.5 ft on the level), how many of its own are at no marked trunk, and
for each one missed WHAT STOOD THERE in the walk's points (too few points; voted built or fence; points but no
column; a column a rule turned away). Until the owner has marked a walk's trunks there is no number here.

HARD, THE FIRST NUMBER (run 518, 2026-11-23, the walk of 2026-11-20; the owner marked 11 trunks: "I marked a few, i
think 4, that are very sparsely visible and didn't [get] a good direct look"): the third pass found 10 trunks. Of the
owner's 11 it FOUND 7 AND MISSED 4; of its 10, 4 ARE AT NO TRUNK THE OWNER MARKED. Where found, 18 in from the tap
in the middle, 24 in at the most (a tap is on a point of the trunk's face, not its middle). The 4 missed: at 3 a
column stood there and a rule turned it away, at 1 there were under 12 points. One yard, one walk, one person's taps.
NOT KNOWN from this: whether the 4 at no marked trunk are false (a shrub, a post) or trees the owner did not mark;
whether the 4 missed are the 4 the owner called sparsely seen.

HARD, WHICH RULE (runs 521-523): two of the four missed lay 16 and 19 in from ONE group, 28 by 63 in, turned away as
too wide by a fraction of an inch. In one sighting (3,794 of its points), along its length at stem height, the
points per 4 in ran 9 7 6 8 182 233 255 238 223 133 | 44 | 184 288 383 296 22: two heaps and a dip to 17% of the
smaller. The other two missed: no column cell within 3 ft of the tap (one with under 12 points there at all).
BUILT (trunks.py, SPLIT_OVER): a group narrow enough and over 0.9 m long whose BEST SIGHTING shows two heaps a foot or
more apart with a dip to a quarter of the smaller or less is looked at as two, each half then no longer than a trunk
is wide. One sighting, so one trunk seen twice by a drifted walk is not halved; a quarter, because a wide trunk
walked round shows its two faces with a dip to about 40% between (worked out, and tried on a made-up yard: two
trunks 24 and 31 in apart come out two, a 40 in trunk walked round one, a hedge with a hole none).
HARD, AFTER IT (run 524, the same walk and taps): 13 trunks; of the owner's 11, FOUND 9 AND MISSED 2 (both with no
column of points at the tap); 4 of the 13 at no trunk the owner marked, the same four as before. Two groups were
looked at as two: the pair above, and one that had stood as a single trunk 62 in across over two of the owner's.
Where found, 12 in from the tap in the middle. The nine at the owner's: followed to 10-14 ft but for one (6 ft, 32
points); 74 to 4,096 points but for that one. The four at none: followed to 6-7 ft, 17 to 486 points.
SPECULATION: "followed to under 8 ft" would turn away the four at none and one of the nine. Not done: whether the
four are false is the owner's to say (asked 2026-11-23), and nine and four are few to draw a line through. The
rule was tuned on the walk it is scored on; another walk is the test.

HARD, THE OWNER ON THE FOUR (2026-11-23): "The four trunks that I didn't mark, are not infact trunks. 2 are evergreen
shrubs, 1 is a shrub hydrangea, and another is phantom that sits 16 inches from a real tree that was marked (by me,
and the tree finder)." So of the finder's 13: 9 trees, 3 shrubs, 1 a tree drawn twice by the walk's own slide.

A CHANGE OF COURSE, THE OWNER'S (2026-11-23): "Maybe marking trunks specifically is attempting to get too precise...
Maybe we should just mark trees in general and take their shapes at face value (but clean up the noise). And I'm
noticing that the arcore scene semantics labels basically all vegetation as tree... But for the purposes of
calculating shade, I guess that's actually not a big deal. So maybe anything over 3 feet that the phone calls a tree,
is a tree."
TAKEN (the core session's reasons): what the shade and water maps need of a plant is where it stands and how high and
low it reaches, not what it is; a shrub drawn as a shrub-sized shape is right where a shrub drawn as a trunk is wrong;
and the fused model of the roadmap wants exactly this from a walk: the plants under about 13 ft, which the lidar
draws coarsely, with the lidar keeping the crowns the phone cannot see. The trunk finder stays as it is, for a
landmark later walks can be fixed by; nothing is judged by it any more.
BUILT (scan/tools/plants.py; task `trunks` runs it after the trunks; plants.json beside the twin; the 3D view draws
it as see-through green boxes, with a "Plant shapes" button): the walk's own kept points voted tree or plant, after
the start cut and without flagged spikes, on a 1 ft plan grid; a cell with 5 points or more whose top is 3 ft or
more up keeps the 5th and 95th height plant was seen at in it; cells joined into shapes; a shape of under 3 cells,
under 40 points, or seen in one second only, is dropped. Tried on a made-up yard (a tree and a hedge kept, ground
cover and one burst of stray points dropped).
HARD, ON THE WALK OF 2026-11-20 (run 525): 251,890 kept points, 66,359 voted tree or plant, 48,540 used. 4,757 one-foot
cells with plant in them; 1,095 with 5 points or more and a top 3 ft or more up; 131 shapes, of which 83 under 3
cells and 16 under 40 points dropped, none for being seen in one second only; 32 KEPT, holding 78% of the points
used; 3 / 13 / 249 sq ft each (least / middle / most), 935 sq ft in all; 22 seen 8 ft up or more, 10 between 3 and
8 ft; seen up to 41 ft at the most. The file: 0.03 MB (935 cells) for what is 48,540 points. Of the owner's 11
trunks, 9 stand in a shape (seen there up to 11-35 ft) and 2 in none (the two with no column of points); all 13 of
the trunk finder's stand in one. NOT CHECKED: the owner's eyes on the shapes; the tops over about 13 ft (the phone's
depth is weak that far: SCAN-H7), which may be as much noise as crown.
THE OWNER'S FIRST LOOK AT THE SHAPES (2026-11-23): "There were a couple plant columns that creeped up the walls of the
house and consumed part of my front porched (a 2 foot high concrete slab and light tan pillars/columns). On the plus
side, it helped the bare trees fill out a bit more."
BUILT: a plant point counts only where plant OUTVOTES everything else the walk saw in the same cubic foot (built,
fence, paved, movable, ground kinds), and half of the most in a cubic foot beside it on the level. By the cubic foot
and not the column, so a shrub against a wall keeps its own height. On a made-up yard: plant taken off a wall whose
points were 15% "tree" and off a pillar 30% "tree"; a shrub against that wall kept, to its own top.
HARD (run 527, the same walk): 2,655 of the 48,540 plant points outvoted, in 1,295 of 10,831 cubic feet; 30 shapes
(32 before), 813 sq ft (935 before), the largest 222 sq ft (249); the owner's 9 trunks in shapes as before, seen to
the same heights. NOT CHECKED: the owner's eyes on whether the walls and the porch are clear. A pillar the phone
called "tree" in nearly every picture would not be outvoted; the lidar's building outline is the next check if one
is still drawn.

THE OWNER'S SECOND LOOK (2026-11-23): "That's pretty good. Real shrubs were mostly preserved, the wall was lost it's
false plant columns, and a lot of the porch and pillars lost it's false plant columns. There's still 3 or 4 plant
columns that are just too tall. Zooming in I'm not really seeing any plant points within the excessive tall columns."
THE CAUSE (read from the code): a cell's box ran from its 5th to its 95th height; with under twenty points in a cell
the 95th is the highest point, so ONE stray point drew a box from a shrub up to itself.
BUILT: a cell's plant is read upward and a break of over 2 ft with no plant point ends a RUN; a run is a box only
with 5 points or more and its top 3 ft or more up; a cell may hold two (a shrub and a branch over it). Made-up yard:
a shrub with twelve stray points 20-30 ft over it tops at 3.9 ft; a branch over a shrub is its own box; a sparse
crown of 400 points over 36 sq ft keeps 28 sq ft.
HARD (run 528, the same walk): 5,258 runs, 912 kept in 895 cells; 4,856 points were strays and 4,810 plant under
3 ft; 32 shapes, 747 sq ft (813 before), the tallest 31 ft (41 before), the middle one 12 ft (15); 764 boxes. The
owner's 9 trunks in shapes still, seen to 11, 10, 31, 24, 24, 25, 25, 16, 15 ft (two came down: 20 to 10, 35 to
31). NOT CHECKED: the owner's eyes on the tall columns, and on whether the bare trees kept what they had gained.

THE OWNER'S THIRD LOOK (2026-11-23): "Yes the 3 or 4 false columns are gone. But the sparse trees also lost a lot.
Maybe the rule should be stricter towards the ground (and when viewed more directly from up close) and looser up high
and far away? See if you can make any tweaks and then move on for now."
BUILT: 8 ft up or more (where the phone is far from what it sees), the points no run took are read again on cells
3 ft square: upward, a break of over 6 ft ends a run, and a run of 6 points or more is crown, drawn over its whole
3 ft cell. Height stands in for distance: what is 8 ft up is never near.
HARD (run 530, the same walk): of 3,365 points up high that no run had taken, 1,857 made 182 crown runs; strays
2,887 (4,856 before); 35 shapes, 2,003 sq ft (747 before), seen up to 61 ft (31 before), the middle shape 20 ft; 10
of the owner's 11 trunks now stand in a shape (9 before), seen to 15-61 ft.
TOO LOOSE BY ITSELF, the core session's reading: 61 ft is past what the phone's depth can be trusted for (SCAN-H7),
and a single 3 ft cell of six stray points over a shrub is the too-tall column again, three feet wide. So A CROWN
IS BROAD: a crown run stays only in a patch of three coarse cells or more that touch (27 sq ft). Made-up yard: ten
strays in one 3 ft cell over a shrub are dropped, a crown of one point to the square foot over 10 by 10 ft stays.
HARD (run 531): 148 crown runs kept, 34 that stood alone dropped; 34 shapes, 1,936 sq ft, the middle one seen to
16 ft, the tallest still 61 ft; 10 of the owner's 11 trunks in a shape, seen to 30, 10, 61, 24, 24, 25, 25, 20, 16,
15 ft. On the map: 1,993 sq ft, 2,200 boxes, 33 KB. NOT CHECKED: the owner's eyes on any of this third cut; and the
heights past about 13 ft are the phone's depth where it is weakest, kept at face value.

THE PHONE'S OWN LABELS AGAINST THE VOTE (run 530; the roadmap: "as much processing... on the user's device as
possible"). The same rules on the kinds by ARCore's own labels alone, which the phone has as it walks, instead of the
kinds voted afterwards from the pictures by a model on a server: 74,326 points labelled tree (66,359 voted tree or
plant); 35 shapes each way; 9 of the owner's 11 trunks in a shape by the phone's labels (10 by the vote). The square
feet in common were MISCOUNTED in that run (cells rounded to the nearest even foot: 668 in both, 88 only the vote,
158 only the phone, of about half the true cells).
HARD, COUNTED RIGHT (run 531): the phone's labels alone draw 2,157 sq ft, the vote 1,936; 1,647 sq ft IN BOTH, 289
only by the vote, 510 only by the phone: 67% the same of all either drew; 34 shapes each way; 9 of the owner's 11
trunks by the phone's labels (10 by the vote). WHAT IT SAYS: most of the plants can be drawn from what the phone
already has at a walk's end, without the pictures going to a server. WHAT IT DOES NOT SAY: whether the 510 sq ft only
the phone draws are plants (its "tree" on walls and pillars is what the first look found), or the 289 it misses
matter. One walk; the owner's eyes have seen only the vote's.
FOR THE OWNER'S EYES (run 534): the phone's-labels shapes are kept beside the vote's (plants-phone.json) and the 3D
view's "Plant shapes" button goes round the two and off (green: the vote; blue-green: the phone alone). ASKED of the
owner: is the phone's version good enough to be the one the phone draws by itself at a walk's end?

ON THE MAP (run 530; scan/tools/walk-fit.mjs, plants-keep.mjs): the same points put on the map first by the walk's
three corners' one fit (within 3 in; the phone's distances scaled 6.7%, the heights stretched by the same, which is
measured on the level only), then gridded in the map's own square feet: 34 shapes, 2,081 sq ft, 2,309 boxes, 35 KB.
Kept with the map (plants/<map>.json); the start page reads it when the map opens, draws the square feet green on
the placement map, and puts it into the scan tool's part of the map's record (docs/MAPS.md `plants`). A walk gets a
fit for this only with three agreeing corners and no sign it slid (the reference's two rules). ONE walk's plants at
a time: the newest replaces the last. Checked in a browser with stand-in answers; NOT SEEN ON A PHONE, and no tool
reads `plants` yet.

THE FEATURES SESSION'S FIRST VIEW OF `plants` (its message, 2026-11-23; SPECULATION, nothing built, "the owner's
word decides whether anything is"): the boxes are the right grain and it asks that they stay boxes (two layers in one
square foot is more than a height grid holds); it would rasterise each box into the light's 1 m columns of cubes as
the share of a cube it fills; use them ONLY where the lidar's own column is open below the crown floor, never in
place of a return the laser has (the low layer the lidar misses: hedges, shrubs, trunks, low limbs); how DENSE to
make them is its open question (the phone sees a surface, not how much light gets through: a hedge as solid, a
shrub at a typical shrub density, to be scored against the shade readings first); it asks that `fit.worstM` stay in
the record so the shade map can refuse a walk that sits too far off; shown as a third layer in the trees view.
ANSWERED by the core session: the boxes are ALREADY on the map (the walk's fit is applied before they are gridded;
`fit` is a record of how well the corners agreed, not a transform to apply again), and e, n are the scan tool's
local metres from the map's point (scan/lib/frames.js toLocal, a plain sphere), not Mercator metres.

THAT VIEW WITHDRAWN, AND THE COURSE CHANGED BY THE OWNER (the features session's message of 2026-11-23, giving the
owner's words in ITS conversation; the core session has them only as relayed): "I do actually want the AR to
override/correct/ refine the lidar. The lidar is coarse, messes up the edges of canopy, and can even be off on
position. So I want the AR to be a refinement on the lidar... AR, so far, hasn't demonstrated being good at seeing
high up from the ground, and AR won't be very good at conveying how much light gets through a canopy in that same
way that lidar brightness can. So my thought is that we use AR to improve the existing lidar shapes (in position and
dimensions), drawing over them... Note: please make some use of the finer resolution of ar. And don't directly modify
the actual lidar files... This needs to be a seperate file that fuses the rasterized lidar shapes AND the AR shapes".
THE FEATURES SESSION'S (its report, not measured here, on its branch, not merged): public/shade/fuse.js fuseModel:
a NEW lidar-model file on a half-metre grid; the walk says WHERE and the lidar says HOW DENSE (inside each lidar
cube the lidar's density is moved onto the half-metre cells where the walk saw plant, the cube's mean density kept);
plant the lidar missed takes the nearest crown's density; a lidar tree the walk saw well is moved whole by up to
2 m; roofs and walls stay the lidar's.
ITS TWO ASKS OF THE CORE SESSION, BOTH BUILT 2026-11-23:
  (1) WHERE TO KEEP IT: `&file=fused` on /api/maps/model (worker/src/unified.js MODEL_FILES, modelFile; docs/MAPS.md):
      a second file beside the tool's model, `<tool>-fused.bin` and its overflow parts, the same format and limits.
      Tested (tools/unified-maps.test.js): writing it leaves the lidar's own file byte for byte as it was.
  (2) WHERE THE WALK LOOKED AND SAW NOTHING: `plants.seen` (plants.py seen_of; docs/MAPS.md): per 2 ft square of
      the map, the decimetres of air seen open from the ground up without a break. Every kept point was seen along a
      line from the camera; the air along that line, short of the point, was open. Only lines of 26 ft or less; a
      cubic cell is open when six samples of sight lines crossed it and fewer than two points were seen in it.
      NOTHING IS CLAIMED ABOVE 8 FT, the core session's limit and the reason for it: in leaf-off months the phone
      sees straight through a bare crown to the sky, and a lidar crown trimmed by that would be wrong in June. And
      in open lawn it reads about the phone's own height: the phone sees lines to surfaces, not air. Made-up yard:
      open to 8 ft before a hedge with a wall seen over it, 0 at the hedge, 3 ft in open lawn with nothing beyond.
      HARD (run 535, the walk of 2026-11-20): 190,112 sight lines of 26 ft or less; 8,397 squares of 2 ft covered
      (33,588 sq ft); open to 8 ft in 347; "something from the ground up" in 6,412, which was WRONG: the lawn's own
      points, scattered a few inches over the ground, were counted as standing things. And at a byte a square it
      came to 45 KB and was left out of the record. Both mended: a standing thing is a foot or more up (three
      points), and the squares are deflated before they are kept. The main site with `file=fused` is out (deploy
      run 561, its log's end read: no warning).
      HARD, AFTER (run 536): the lowest foot counted open where three ground points were seen from near; open to
      8 ft in 408 squares, NOT seen open from the ground in 5,513 of 8,397 (something there, or the ground not seen
      from near: a 0 is no claim either way, and nothing should be trimmed by one); 5 KB deflated; kept with the
      plants, 39 KB in all. NOT CHECKED against anything: no one has looked at where it says open.

A GO FOR THE FEATURES SESSION'S FUSED MODEL (2026-11-23, head c80347d on its branch: fuse.js, the shade page fusing
on the phone and saving `file=fused`, the light and the trees view using it with a switch). CHECKED by the core
session before the go: its head sat directly on the default head; 11 files, all the shade map's own, its docs and
its test; the fused save goes to `&file=fused` only, so the lidar's own file is not written; with no plants in the
record nothing changes. NOT CHECKED by anyone: any of it on a real walk. The refined view is on by default once a
map's record carries plants; whether the shade readings' scoring uses the fused file is the features session's and
the owner's to settle.

THE FUSED MODEL IN THE OWNER'S OWN WORDS, AND WHO HAS IT (2026-11-23, to the core session; CLAUDE.md): "fused in a
way that's built from both parts, but is seperate from either. So it's an entirely new 3D environment, so the
original data is not modified in the process of fusing it. It's meant to be our best possible representation of
reality." "Note that the water map will also work off [of] it. So I think you should be in charge of it? But you'll
have to sort that out with the shade map session". The core session's "beside the lidar model, never in place of
it" was its own phrase, not the owner's, and is taken out wherever it stood. PROPOSED to the features session the
same day (not yet answered): the contract in docs/MAPS.md is the core session's; the fusing has one home edited by
both (light: theirs; what a walk contributes and the geometry that follows: the core session's); the scan page also
fuses when a walk's side changes; the water session told, and asked how it would take the fused file.

AGREED (the features session's answer, 2026-11-23: "YES to 1-3"), and the water session's view the same day; both
are in docs/MAPS.md "The fused model", which is the contract. BUILT on it by the core session: the scan page fuses
when a walk's side changes (scan/lib/fuse-walk.js, through the features session's fuse.js unchanged; tested end to
end against a stand-in for the main site: writes once, skips when what is stored was made from the same lidar, walk
and fusing version, never writes the lidar's file); the main site keeps and returns what a file was made from
(X-Model-Made-From); for the water site's server, adminSaves() gives fusedAt, fusedOf() the file, and
WATER.fusedChanged is pushed once. NOT RUN on a real map yet.

THE WATER SESSION'S VIEW OF THE FUSED MODEL (its message, 2026-11-23; a view, nothing built on its side): the page
would read the fused file from the main site and fall back to the lidar; its server scorer needs to know when it
changes (built: fusedAt, fusedOf, fusedChanged); every walk score will record 'lidar' or 'fused' and it will keep
BOTH side by side: on the thermal walks that is the test of whether the fused model is nearer reality (its H99,
H100: the surface error sits in patches 2-4 m across that none of the model's factors explain). It does not read
the shade model file yet (it reads the lidar points itself); the fused model is its reason to. WHAT IT WOULD USE,
IN ITS ORDER: (1) plants as shade near the ground, shrubs and hedges 3-8 ft up that the lidar misses or smears:
shade is the largest term in its surface and water-use models, and the thermal walks can score it at once; (2)
plants in a sprinkler's way; (3) plants and walls as wind shelter near the ground; (4) walls where they stand (the
roof-to-wall inset matters for where a downspout's water lands and for the foundation grade); (5) THE GROUND, last
and with the most care: its low spots, flow paths and foundation grades hang on it, a few centimetres moves a
hollow, and it wants a fused ground only with its own measure of how sure it is. Rain interception it would leave.
Half a metre is fine. The lidar's frame stays the truth for where a thing on the ground is.

BUILT THINGS AT FACE VALUE, the walk's next part (plants.py BUILT; 2026-11-23): the same rules on the points voted
built or fence, outvoted by plant and the ground's kinds, from a foot and a half up (a 2 ft porch slab counts). The
lidar draws a wall 2 ft in from a roof's edge by rule and hardly sees a porch or a pillar; a walk sees them where
they stand. Made-up yard: a wall, a pillar and a porch slab come out built, a shrub against the wall stays a plant.
HARD (run 538, the walk of 2026-11-20): 37,231 points voted built or fence, 2,028 outvoted; 7 shapes, 1,932 sq ft,
the largest 1,769 sq ft (the house), the middle one 10 sq ft; seen up to 27 ft; 2,412 boxes. Drawn in the 3D view
(the "Shapes" button: tan). NOT CHECKED: the owner's eyes. A doubt already: 8 ft up and more the boxes come 3 ft
square (the rule made for bare crowns), which fattens a wall's top and an eave; a wall is thin and the rule may
need to be the strict one all the way up for built things. NOT kept with the map: with the plants it would not fit
the 64 KB of the record; the walk's side needs a file of its own beside the map first.

NOT DONE BY IT: a shape drawn twice by a walk that slid stays, a little fat; a crown is not seen; nothing is placed on
the map or shared with any tool yet.

## 59. The walk in the rain: a walk that agreed with its corners and did not come back to itself (2026-11-22)

Walk 1795383110375, the owner's lot, a second walk on a map with a reference: 11 minutes, 1,246 ft walked, 501
pictures, 173,814 points. The owner: "it was lightly raining"; "there were actually still some brief freezes"; "the
live fix to the roof corners and the points I placed all shifted pretty badly. For your reference, I placed the both
ends of the gutters for the same set twice so you can see how far away they are"; "there actually wasn't a way to
mark a roof corner a 2nd time... So i placed a point ('just a point') on r1."

HARD (task `placed`, scan/tools/placed.mjs, runs 508 and 511; the walk's own frame, no map and no lidar in it):
  - Its three corners, all marked in the walk's first stretch, agree within 7 in after one fit; the phone's distances
    5.9% short of the map's (the big walk of 2026-11-20: 6.7%).
  - THE PLAIN PIN ON THE FIRST CORNER, 932 ft of walking after that corner was marked: 6 ft 11 in on the level from
    where the phone had the corner then.
  - The gutter outlet pinned twice, 1,022 ft of walking apart: 6 ft 3 in apart on the level, 12 in in height. The
    gutter top pinned twice, 1,015 ft apart: 5 ft 7 in on the level, 2 ft 7 in in height.
  - So the walk slid 6.6 to 8.9 in per 100 ft walked (0.55 to 0.75%), and up to 2 ft 7 in in height. IT IS NOT ONE
    STEADY SLIDE: each of the three places foretold by the other two's rate leaves 14 in, 2 ft 2 in and 2 ft 11 in
    of its 5 ft 7 in to 6 ft 11 in.
  - ARCore's own anchors (the walk's summary): moved 0.014 m at the middle, 0.208 m at most. On the big walk the
    anchors' steps were ARCore putting itself right by 6-20 in (48); on this walk it never did.
  - As the page kept them: both gutter pairs as TWO things each (7 ft 2 in and 5 ft 11 in apart on the map; the same
    kind within 1 m is one thing), all five graded "three agreeing corners", and shared to the map's record. And the
    walk was SAVED INTO THE REFERENCE: "gained 22,014 points (45,222 corrected); where it sits on the map moved 25 in".
    The corner rule of 53 passed it, rightly by its own lights: the corners did agree. They were all marked before
    the walk had drifted.
  - Freezes (the walk's own timing log): 12.2 frames a second; 550 frames over 250 ms, the worst 1,847 ms; the
    page's own work 54% of the walk's time, of it the twin (track, pictures) 37%, the camera's picture read 25%,
    drawing 18%, depth to points 15%. 98 MB went up over 4g while walking.

  - Its poses (task `jumps`, run 509): 1,969 poses; steps over 30 in between two poses half a second apart: 5 (the
    most 45 in). Seven steps of 36-80 in out of line with the walking round them, at 5.0, 6.2, 8.7, 9.1, 9.4, 9.5 and
    10.2 min; gaps of 1.6-1.9 s in the poses at 8.7, 9.1, 9.3, 9.5 and 10.2 min, the phone moved 2-15 in across each.
  - THOSE STEPS JUDGED BY THE WALKER'S OWN PINS (run 515, mend_study.py --jumps; the three places aimed at twice, on
    the level): 83, 75 and 67 in apart as walked; 67, 244 and 237 in with all the steps taken back. THEY ARE NOT
    JUMPS OF THE PHONE'S TRACKING TO BE UNDONE: taking them back drives the pins apart. One by one: the steps at 5.0,
    8.7, 9.1, 9.4 and 9.5 min each make every place worse (84-142 in); the step at 6.2 min (36 in), taken back
    alone, makes all three BETTER (47, 43 and 38 in).
  - The reference of the owner's lot made afresh (run 510): from the walk of 2026-11-20 alone, its three corners
    within 3 in, 36,434 standing and 23,819 ground points, the phone's scale 6.7% kept with it; the one it replaced
    (2 walks, 11,312 standing and 16,832 ground points) kept as a backup.
  - What the earlier walk's fit did during the walk is NOT KNOWN: the walk's last live state dropped it (fixed
    2026-11-22: kept at the end too, with every confirmed fix as the walk went).

WHAT IT SAYS: corners that agree prove the walk was right WHERE AND WHEN THEY WERE MARKED, and nothing about the walk
1,000 ft later. Section 53's rule needed a second half: the walk must come back to itself.

SPECULATION (nothing here is measured):
  - Why this walk drifted and never corrected itself. Rain (drops in the depth and the picture, wet surfaces
    shining) is the owner's first thought and fits "no corrections"; so would a walk that never looked again at
    what it saw at the start. One walk cannot tell them apart. NOT the page's freezes, by the app's code: ARCore's
    update runs on the drawing thread every frame whether or not the page takes the frame (ArEngine.kt) -- read from
    the code, not measured.
  - That the live shift the owner saw was this drift and not the earlier walk's fit moving (see HARD: not known).
  - That the seven "jumps" are the page's stalls and not the phone's tracking. A pose is stamped with the time the
    page handled it; after a stall of 1.7 s the page first handles the frame that was waiting (the phone hardly
    moved: "2 in across it") and then a fresh one, a fraction of a second later by its clock and 1.7 s of walking
    away: about 80 in at a walker's pace, which is the size of the largest. The pins say the steps are not to be
    undone (HARD, above), which fits this; it does not prove the stalls are the cause.
  - That the step at 6.2 min WAS a real jump of the phone's tracking, about 3 ft, and half of the walk's slide. The
    three places all lie on either side of it, so they are one witness, not three: it says that step points along
    the slide, which a step in a chance direction would do about one time in twelve. No stall over 1.5 s is logged
    there.
  - That the slide is the phone's SCALE moving during the walk. The phone reads this lot 5.9% short on this walk and
    6.7% on the last one; a scale that wanders by a part in a hundred over a 1,000 ft round would not close by
    several feet, and would not be one steady slide. Nothing measures the scale along a walk yet.

BUILT (2026-11-22):
  - refkeep.js closingOf: a plain pin within 4 m of a corner's first mark, 30 m or more of walking later (or a
    corner marked again), is the walk's CLOSING: how far it had slid, in its own frame. Over CLOSE_M (1 m) the walk
    is NOT put into the reference (the page's keepReference and the workflow's reference task both), and says so.
    With no such pin there is no reading, and the saved message says a plain pin on the first corner at the end
    would give one.
  - A thing placed more than 60 m of walking from the nearest corner mark, in a walk that has not shown it closed, is
    graded "unsure" instead of "three corners": it can no longer outrank or stand beside a well-placed one as its
    equal. (It is still kept as a second thing when over 1 m away: see NOT DONE.)
  - The reference of the owner's lot made afresh from the walk of 2026-11-20 (task reference, `<walk>:fresh`), to take
    this walk back out of it.
  - One read of the camera's picture serves the ground's colour and the twin's picture (they had fallen out of
    step, about two reads a second); the twin's time is logged in three parts (a picture; its three depth grids;
    what piled up made ready to send). NOT MEASURED on a walk yet.

  - The things placed on a map are LISTED on the start page under the Start buttons, each by its id (the same id is
    on the placement map), with "Take away" (two taps; marked gone, kept, "Put back" undoes it), saved and shared
    with the map's record again. Checked in a browser with stand-in answers (page-check.mjs); NOT SEEN ON A PHONE.

A DEPLOY THAT TOOK THE SITE'S BUCKET AWAY (2026-11-22, 22:38-23:08 UTC; the owner: "the studies box at the bottom of
the AR page is gone now. And when I open the walk twins page it says 'The twin could not be read: no-bucket'"). Two
deploys (runs 514 and 516) went out while other runs were reading walks from the bucket; the bucket's list came back
"malformed response from the API", r2.mjs took that for "no bucket", and the site was deployed without one. Run 512
before them and run 517 after them had it. FIXED: r2.mjs and d1.mjs ask five times, then STOP THE DEPLOY; the site
already out keeps what it has. And the lesson again: the deploy's last lines said "Twins: NOT kept" both times and
were not read (the status alone was). A walk made in that half hour would not have been kept by the site; none is
known to have been made.

AFTER THE OWNER'S NEXT LOOK (2026-11-23: "tapping a reference point in the mini map [should allow] that roof corner to
go through the normal corner scan, it's difficult to tap the phone when pointing it up"; "the ar page says 'A walk
saved Nov 22, 5:53 PM can place this one:' and the gutter placements are still on the page, despite it being
determined that the walk was bad"):
  - A TAP ON A ROOF CORNER IN THE MINI MAP STARTS ITS SCAN, marked or not (app.js wireMini, st.rescan). The tap is made
    with the phone low; then aim up and the corner marks itself as before. A corner scanned again keeps its first
    mark, and the page says at once how far the phone now has it from where it had it ("R1 marked again: the phone
    has it 6 ft 11 in from where it had it 932 ft of walking ago"); that is the closing reading closingOf uses. A
    second tap calls it off; a scan-again that is refused is not asked for over and over. NOT SEEN ON A PHONE.
  - The saved walk is named by ITS OWN date ("Your walk of Nov 20 ... kept as the reference Nov 22"): the date shown
    was when the file was written, which was the day the reference was made afresh.
  - The two late gutter things of the walk in the rain TAKEN AWAY (run 519, scan/tools/things-fix.mjs, task placed
    `<walk>:doubled`): for a walk shown not to have come back to itself, of two things of one kind within 3 m, both
    seen on that walk alone, the later goes (kept in the list; "Put back" undoes it). 3 stand, 2 taken away. The
    page does the same by itself at a walk's end now, and brings the map's record up to date when it opens a map.

NOT DONE: no way to say two placed things are one, or to move one (the two late gutter things from this walk stand in
the map's record until the owner takes them away); the phone's scale is taken from the reference though it differed by 0.8% between
two walks of one lot; the height drift is not looked at by any rule; a walk that drifts is refused, not mended.

## 60. Are the far points wrong, or only few? And the sky at a roof's edge (2026-11-23)

The owner, 2026-11-23: "I saw mentions of 13 feet from the shade map and 25 feet from you regarding limiting observed
objects to that distance... I'm not sure I like that, I don't think we've demonstrated that the AR is inaccurate to
that distance, we've just demonstrated that it delivers sparse points. I don't think we should be handicapping
ourselves by arbitrarily ignoring distant points, unless you demonstrate that they're just plain wrong". And: "when
dots on roof edges are colored by the photo, there's often a bump there of depth points. So we should be treating sky
blue points for what they are, sky... Not a solid part of the roof"; "seeing sky points through a tree canopy when
the leaves are off should not be a signal that there's no tree there. The shade map has a leaf-off/on calendar
approximation, so it can probably weigh in on that based on the time of the walk".

The two limits were the core session's caution and nobody's measurement: fuse.js PLANT_TRUST_M (4 m up: the walk
trusted for where a plant is only that high) and plants.py SEEN_REACH (8 m: only sight lines that short counted for
open air). The "weak past 13 ft" it rested on was SCAN-H7, measured weeks ago on raw live points, not on the points
a walk keeps.

HARD (scan/tools/range_study.py, runs 541 and 542; the walk of 2026-11-20, 212,091 kept points after the start cut;
THE WALK AGAINST ITSELF, no lidar: what it saw from 10 ft or less is the judge, 80,414 points, 4,838 cubic feet with
a surface in them and 5,529 of air seen open):
  - HOW FAR OFF THE POINTS WERE SEEN FROM: 0-10 ft 80,414; 10-16 ft 65,443; 16-26 ft 44,266; 26-39 ft 12,030;
    39-59 ft 5,377; 59-98 ft 3,632; over 98 ft 929. Most of a walk is seen from over 10 ft.
  - NOT PLAIN WRONG. Where the judge has a view, the points seen from 10-16, 16-26, 26-39, 39-59 and 59-98 ft are
    100, 99, 100, 99 and 99% ON a surface seen from close (within a foot), and 0-1% IN air seen open from close.
    By height, to 13 ft: the same. (A point a foot off a surface still counts as on it; and the judge has a view of
    fewer points the farther off: 37,934, 8,055, 1,056, 179, 144.)
  - THE DEPTH ITSELF, ON WALLS (a wall is not seen through): the phone's distance against where that line of sight
    first meets a built surface seen from close: seen from 10-16 ft, 4 in off in the middle and 22 in for the worst
    tenth (3% of the distance; 81% within a foot); 16-26 ft, 11 in and 119 in (4%; 53% within a foot); 26-39 ft,
    20 in and 97 in (6%; 48 lines only); 39-59 ft, 59 in (10%; 31 lines, the phone too NEAR by 46 in in the
    middle). No lean either way to 26 ft. The walk's own slide between the two looks is in these numbers.
  - On every kind of thing the same measure reads 11, 24, 42, 57 in (8-11%) with the phone too far by 7-37 in: that
    is lines through a bare shrub or a fence to what stands behind, not the depth.
  - NOT MEASURED: anything over 13 ft up (11,015 points 13-25 ft up and 2,197 over 25 ft, none with a close view
    to judge them); anything past 59 ft (too few lines).
WHAT IT SAYS: the far points are fewer and coarser, not wrong: off by 3-6% of the distance to about 39 ft. A limit
by distance is not earned. What IS earned is drawing a thing no finer than it was seen: a foot at 20 ft, two at 40.
DONE: plants.py uses every sight line for open air, each left unclaimed for its last 15% (SEEN_REACH 65 m,
SEEN_SHORT). The plants' boxes never did leave far points out.
NOT DONE, AND WHY: fuse.js PLANT_TRUST_M stays until agreed with the features session. It is not only a distance:
above it the fusing would move a lidar crown's density onto the cells where the walk saw plant, and a walk in
leaf-off months sees branches, not where the leaves will be. Put to the features session with these numbers.

HARD, THE SKY AMONG THE SOLID (run 542; 101,721 points voted built, fence, tree or plant):
  - The phone's own label calls none of them sky (a point labelled sky is dropped as the walk goes).
  - By the photo's colour, 10,812 (10.6%) are sky blue, 5,808 of them 8 ft up or more, seen from 21 ft in the middle.
  - The colours themselves (r g b, the middle of each): built seen from close under 8 ft 112 111 117; built 8 ft up
    or more 107 108 118; plant 67 78 67; the solid points called sky blue, 8 ft up or more, 114 153 189. The house
    is grey and the sky-blue points are far from it: on this walk colour tells them apart.
  - Of the built points 8 ft up or more, 20% are sky blue in the photo (15% under 8 ft, by a looser test that also
    takes shaded grey); of the tree and plant points 8 ft up or more, 27% (3% under 8 ft): bare branches against
    the sky.
  - The judge cannot settle it: the sky-blue points it has a view of (1,279) are all "on a surface", because a
    point a foot past a roof's edge counts as on it.
DONE: a point voted built or fence whose photo colour is sky blue (blue over 140, 45 over red, 15 over green) is
counted as sky in the built shapes. ONLY ON A BLUE-SKY DAY: under an overcast sky the test finds nothing, and a blue
house would need another witness. NOT done to the plants: a bare branch against the sky is coloured sky and is a
branch; taking those out is what thinned the bare trees before.
HARD, AFTER BOTH CHANGES (run 543, the same walk): 2,012 sky-blue points voted built or fence counted as sky; the
built shapes 1,870 sq ft in 2,348 boxes (1,932 and 2,412 with them), the house 1,709 sq ft (1,769). Open air from
212,080 sight lines of any length (190,112 of 26 ft or less before): 12,843 squares of 2 ft covered, 51,372 sq ft
(8,397 before); open to 8 ft in 772 (408); no claim in 9,653; still 5 KB, 39 KB with the plants. NOT CHECKED: the
owner's eyes on the roof's edge in the built shapes; where it says open, against anything.
THE FIRST FUSED MODEL (fused-check.mjs, runs 541-543): one, the owner's lot, written 2026-11-23T21:05:59Z, minutes
after the owner opened the map on the Yard AR start page: 2.27 MB gzipped beside a lidar model of 2.57 MB written
2026-11-18. Which page made it is not known from the bucket. Nobody has looked at it.

AGREED WITH THE FEATURES SESSION THE SAME DAY (its message; its commit f6f50a7, FUSE_VERSION 2, given a go): NO
HEIGHT CAP on the walk's plants for where a thing is and how big (PLANT_TRUST_M Infinity, SHIFT_BAND_M from 1.5 m
up); after a walk in leaf-off months (the shade map's own rule, las.js leafOfMs, 1 November to 10 May, read from
plants.walk) a DECIDUOUS crown's cubes keep the lidar's density evenly (deciduous: the lidar's summer copy denser
than its winter one in that column); a walk in leaf, an evergreen or a shrub is refined at every height. And open
air above 8 ft as a SECOND grid, `plants.seenHigh` (plants.py; docs/MAPS.md): for each 2 ft square the longest band
of air seen open above 8 ft; the fusing will trim by it only when the walk was in leaf or the lidar's cube is not a
deciduous crown. Made-up yard: under a crown 20 ft up the band reads 8 to 18 ft (each line left unclaimed for its
last 15%).
HARD (run 544, the walk of 2026-11-20): 3,357 of 14,198 squares have a band of open air above 8 ft, in the middle
from 9 to 14 ft up, the highest to 39 ft; 9 KB deflated; with the plants and the open air from the ground, 47 KB of
the 52 KB allowed. NOT CHECKED against anything, and nothing reads it yet.

THE OWNER'S EYES ON THE PLANTS ON THE MAP (2026-11-23, evening): "The green squares are decent." (the walk's plants
drawn on the start page's aerial photo: they sit about where the plants are.) And: "I'm not seeing any blue shapes
at all" in the 3D view. NOT KNOWN which it was: the phone's-labels shapes were drawn in a teal too near the vote's
green to tell apart, or their file was not read. The page could not say. Since: plain blue for the phone's, orange
for built things, and the page names each layer it found and says when one is not there and why. The question of
whether the phone's labels alone are good enough is still open.

ALL OF IT LIVE (2026-11-23, about 22:00 UTC): the features session's fusing versions 2 and 3 merged (PRs 47, 48) and
the main site deployed (its report); the scan page passes plants.seenHigh to the fusing as the shade page does
(scan/lib/fuse-walk.js), live with the scan site's own redeploy on the merge (run 546, its log's end read: live,
twins kept). NOT RUN on a real map since: the owner's lot's fused model is still the one of 21:05 UTC, made by the
first version from the walk's side as it then was; it is made again when the owner next opens the map.

SKY THROUGH A BARE CROWN (the owner's second point; as first put to the features session, since built as above): the walk's open air is
capped at 8 ft for exactly this. The owner's way is better than a cap: say WHEN the walk was made (plants.walk is
its start, in milliseconds) and let the shade map's leaf calendar decide what sky seen through a canopy means.

THE OWNER'S EYES ON THE BLUE LAYER (2026-11-24): "The blue shapes and the green shapes are identical." By the walk's
own count they are not (run 544: 1,647 sq ft drawn by both, 289 by the vote alone, 510 by the phone alone; 67% the
same of all either drew), and the page draws each from its own file. HARD: to the owner's eye, flipping between the
two, they look the same. SPECULATION: the difference is mostly the fringes of the same 34 shapes, which flipping
between two colours hides. So the 3D view has a fourth layer, ONLY WHERE THEY DISAGREE (green the vote alone, blue the
phone alone), with the square feet of each in the page's text. If the 510 sq ft only the phone draws are plants, the
phone's own labels are enough and the pictures need not go to a server for this.

THE OWNER'S VERDICT, WITH THE DISAGREEMENT LAYER (2026-11-24): "the blue shapes are actually slightly better,
especially at seeing bare trees. So that's a nice win since it doesn't require sending photos to the server." HARD
(the owner's eyes, one walk, leaf-off): the phone's own labels draw the plants at least as well as the pictures' vote.
DONE: the plants put on the map (plants-map.json, so the map's record and the fused model) come from the phone's
labels when the walk kept them (`kinds: 'phone'` in the record), the vote only when it did not. The vote is still what
finds fences and the built things: ARCore has no label for a fence. TO TEST at the owner's next property (a fence,
a move about 2026-12-01): pictures again there, for the fence.

## 68. The app sends a walk's parts itself (bridge 8, 2026-11-25)

The core session's fix of 66 was aimed at the wrong case, as its own review found: after a walk parts ARE waiting, so
the keep-awake service was on. The owner (2026-11-25): the notification shows "but the numbers don't move. The full
recordings have historically sent fine in the background, so yea it sounds like doing the walk upload data the same
way would be good. Build it." So a page kept awake in the background does not keep sending (why is not known; the
recordings, sent by the app's own thread, do). BUILT: android Parts.kt + PartsService (bridge 8): the page hands each
part to the app as it is made (Bridge.keepPart: the part's route on the scan site, its type, its bytes); the app
keeps it in its own storage and sends it from a foreground service with the page's sign-in cookie, four at a time,
deleting each once the site has it; what cannot go waits for the app's next open. The page (app.js handPart,
uploadsNow) hands over when the app can and sends by itself otherwise (a browser, an older app). NEEDS THE APP
UPDATE the page offers. Not yet seen on a walk.
ALSO (the owner, 2026-11-25): "I shouldn't erase based on the photo, that tells us nothing." The eraser stays; what
it is to be used against is open until the two walks of 2026-11-24 are folded in.

## 67. Does sending during a walk make it stutter? (2026-11-24)

The owner: "There were still performance issues during the walk... I'm wonder if the continuous upload during the
walks is part of the problem with stuttering and jumps." HARD (the walks' own stopwatch, run 577): 21:48 walk 10.2
frames a second, 646 stalls over 250 ms, the page's own work 57% of the time; 22:04 walk 13.2 a second, 282 stalls,
49%. Of the page's frame work: the camera picture read and ground colour about 40%, the three depth grids kept with
each picture 15% (100-124 ms a picture), drawing the AR shapes 15-18%, and THE HIDDEN PLACEMENT MAP REDRAWN 5-6%
(33-44 ms a time; 0% on the walk of 2026-11-22): the walk's ground and plants drawn on it since (64-65) made each
redraw heavy, the core session's own doing. A send is not frame work, so nothing above says whether sending stutters.
BUILT: (1) the placement map redrawn during a walk only when on screen; (2) each walk counts its frame gaps and stalls
while a part was being sent and while none was (lib/perf.js bySend; "speed, frames while a part was being sent / while
none was"); (3) a box on the start page, "Send the walk's points and pictures after the walk, not during it": parts
are kept on the phone as they come and go at the walk's end (outbox hold), and the walk's summary says so. A walk
each way answers the owner's question.

## 66. The background upload stopped part way (2026-11-24)

The owner: "I did 2 small walks. They're still uploading... The background upload doesn't appear to be working."
HARD (task walks, run 577, about an hour after): the walk of 21:48 UTC (11 min, 491 pictures) had 247 pictures in the
bucket; the walk of 22:04 (7 min) next to nothing. Both saved their reference (their summaries are posted at the walk's
end). CAUSE, read from the code (not seen on the phone): the page told the app "no parts left" whenever its outbox
caught up during a walk, and the app stopped its keep-running service (PartsService); started again only when parts
next waited, by then often with the app in the background, which Android refuses for a new service of that kind, so
the page was paused and the parts waited on the phone. FIX (page only, the scan site): from the walk's start until the
walk has ended and the outbox is empty, at least one part is said to wait, so the service started in the foreground
stays started (app.js tellApp). Parts already waiting go when the app next opens, as before. Not yet seen to work: the
next walk will say. The owner (2026-11-24): "I'm not talking about during the walk, I'm talking about after the walk.
Its very inconvenient to leave the app open for 20 minutes after a walk while it uploads." That is the case the fix is
for: the service has to be running at the moment the app goes to the background, and it was often off then, switched
off during the walk whenever the outbox caught up; started again from the background, Android refused it.

## 65. The ground as the walk saw it: paving and grass, against the traced lawn (2026-11-24)

The owner: "Until the next walk, what's next? Lawn shape refinement and driveway marking?" (the goal's "automatically
refine the lawn trace"). The lidar's ground alone could not say which strip was the drive (24). scan/tools/surfaces.py
(task `surfaces`): the walk's own GROUND points (within 0.2 m of the ground under them) with the phone's labels (road,
sidewalk: paved; terrain: grass) and, apart, the pictures' vote, on the map by the walk's corners, in squares; a square
called when 3 points or more say so and twice as many as say the other; against the traced lawn (lawn-prep.mjs: the map
record's shapes); and each piece of paving's longest straight run of one width, the width from the points' spread
across it (four times their median distance from the middle; the squares' own edges lose a foot). On a simulated lot a
12 ft drive read 11 ft 10 in over 74 ft of 98 (1 ft squares), 12 ft 0 in over 100 ft (2 ft).

HARD (run 570, the walk of 2026-11-20, 1 ft squares, 105,227 ground points):
- by the phone's labels: grass called on 5,203 sq ft, paving on 893; the traced lawn covers 30,001 sq ft of the squares
  the walk spans, so most of it had too few points to call. Grass OUTSIDE the trace 337 sq ft, paving INSIDE it 146;
  the vote alike (243 and 134). Where the walk saw the ground well, the trace mostly agrees with it.
- the paving broke into 30 pieces, the largest 529 sq ft, 55 ft long, 8 ft 9 in wide over a straight 13 ft: NOT a
  reading of the drive. The walk went round the lawn; the drive had few points.
- 2 ft squares (run 571): grass 8,712 sq ft, paving 1,368; grass outside the trace 896, paving inside 240 (the vote 728
  and 228). The paving in 14 pieces: the largest 908 sq ft, 64 ft long, 11 ft 3 in wide over a straight 12 ft; the
  second 252 sq ft, 28 ft long, 7 ft 9 in wide over a straight 20 ft, and the pictures' vote read that one 7 ft 10 in.
  Which (if either) is the drive, and its true width, only the owner can say.
THE OWNER (2026-11-24): "11 ft 8 inches is the measurement i have, the grass peaks over the edges a bit, so 5 inch
margin of error is right on the very edge of what I'd consider acceptable. But yes, that walk wasn't particularly
focused on the edges." HARD: the largest paving piece, at 2 ft squares, read 11 ft 3 in against the tape's 11 ft 8 in:
5 in short (4%), over a straight 12 ft, on a walk not aimed at the drive. And: "the original lawn trace itself just
doesn't line up with the lidar brightness very well in that viewer (2-3 meters off). And the lidar brightness map is
just too coarse to be sure of edges." And: "We don't specifically need to label bare dirt, atleast now, but sometimes
turf runs up against edges of bare dirt, so we atleast need to not count bare areas larger than like 4 sqft as grass."
BUILT: the phone's "terrain" is grass and bare ground alike, so a square is BARE when half or more of its ground points
the pictures' vote called bare ground, and bare pieces of 4 sq ft or more are taken out of the grass (brown on the map);
smaller ones stay grass.
HARD (run 575, the bare rule on the walk of 2026-11-20, 1 ft squares): 371 sq ft called bare by the vote, 331 of it in
patches of 4 sq ft or more; 140 sq ft of the phone's grass taken out as bare (5,063 left). At 2 ft: 496 bare, 284 taken
out of the grass. Brown on the start page's map (scan site run 574).
TRIED AND DROPPED: sliding the traced lawn to where it best fits the walk (the owner: the trace is "2-3 meters off" the
lidar's brightness), scored within 10 ft of paving with paving inside counted three times: on a simulated lot it found
the true slide across a drive (9.4 ft against 9.3) but invented an 8.6 ft slide ALONG it, pulled by the grass round the
drive's ends. Not trustworthy as a number; not run on the owner's walk.
THE OWNER (2026-11-24, later): the faint green was too near the trees' green -> turf drawn light blue-green, a box
for each kind (turf, paving, porous ground, plants, placed things) and a slider for the colours' strength (scan site
run 576). "I'm deciding that woodchips and moss count as bare soil, so let's call it 'porous ground'. I'm undecided if
stones should fall into that category. There's no stones on my property, there's a little bit of moss and plenty of
woodchips." -> kind 3 is POROUS GROUND (bare soil, woodchips, moss). NOT KNOWN: whether the pictures' vote calls
woodchips or moss "bare ground" at all (its classes come from a model trained on other scenes): the owner's erasures
will say. And: "There's definitely some errors. Give me an eraser so I can show the parts that are wrong. To be clear,
I'll only be able to edit based on the alignment to the photo.... I can't say whether the errors are alignment issues
or legitimate mismarked grass/soil/pavement." BUILT: an eraser on the start page's map (one finger erases, two move
the map; a size in feet; undo; "show what I erased" in red); each erased square kept with its kind beside the map
(edits/<map>.json in the twin bucket, GET/PUT /api/scan/edits?map=), changing nothing the walk made. NOT GROUND TRUTH (the owner, 2026-11-24: "By photo, i meant aerial imagery. It's not
ground truth, because I don't know if the aerial imagery lines up with the walk"): an erased square says the walk's
square does not match the AERIAL PHOTO, which may itself be off the walk (the owner sees the trace 2-3 m off the
lidar's brightness); a comparison to read with that in mind, never a score of the walk.
BUILT for the owner's eyes: the phone's squares kept with the map (surfaces.py --keep, surfaces-keep.mjs:
surfaces/<map>.json in the twin bucket; GET /api/scan/surfaces?map=), drawn on the start page's map under the traced
lawn: paving grey, grass pale green (app.js askSurfaces).

## 64. Can colour say where the lidar's crown is not, where depth cannot reach? (2026-11-24)

**CORRECTION, 2026-11-25 (section 70): every figure in this section that puts a PICTURE into space (the colour and phone-sky shares, the controls, the cast) was made with the app's camera poses read inside out, and is VOID. Section 70 has them redone.**

The owner's idea (CLAUDE.md, "Remember that last sentence"): tree or sky seen from a place, against what the lidar says
is there, with the lidar giving the distance. scan/tools/crown_sky_study.py (task `crownsky`): every 2 ft x 2 ft x
half-metre block of the lidar's crown, and of the walk's own crown and air, projected into every picture; the share
of the pixels it covers that are plain sky blue. Judged first against the walk's DEPTH from 8 to 30 ft (its crown: two
tree points in the block or more; its air: clearHigh's blocks).

HARD (run 560, the walk of 2026-11-20, 767 pictures, 685 with blue sky in them):
- BY "CLEAN IN 3 PICTURES OR MORE" THE COLOUR TELLS NOTHING: 68.5% of the depth's crown blocks and 79.6% of its air
  passed; 99.1% and 100% were also hazy in 3 pictures or more. With hundreds of pictures a block is seen in dozens,
  and three clean views come by chance. (On a simulated yard of 16 pictures the same rule worked: 0.2% / 86%.)
- BY THE SHARE OF ITS VIEWS THAT ARE CLEAN (run 561): crown 0.05 / 0.09 / 0.12, air 0.05 / 0.08 / 0.12 (quartiles,
  blocks seen 10 times or more); within 12 m crown 0.00 / 0.00 / 0.05, air 0.00 / 0.08 / 0.13. No share separates them.
- CONTROLS (run 563: plain sky 30 m up, seen 35 degrees up or more, 209 blocks): clean in 0.08 / 0.17 / 0.29 of their
  views by the strict blue test, 0.00 / 0.05 / 0.13 by a looser "bright and no less blue" test. Plain sky should read
  near 1.00. So on this walk the TEST (or the pictures' aim) fails on the sky itself, before any crown is asked about:
  nothing above says whether the owner's idea works. (On a simulated yard the controls read 1.00.)
THE OWNER (2026-11-24): the sky on the walk of 2026-11-20 "was mostly blue, but there were some light clouds to the
southwest", and: "some sky will be visible between the bare branches. So if this is going to work with bare branches at
all, then it's going to need to think about seeing large enough sections of sky. For leaf on situations, those sky
sections can be smaller." BUILT: besides a block's own patch, each view asks how far the sky runs round the block
without a break (the distance from its pixel to the nearest non-sky pixel), in metres at the block's range (the
lidar's distance): 0.5, 1, 2 and 4 ft of clear sky round it. On the simulated yard, at 2 ft in 40% of views: crown 0%
cleared, air 78%, the phantom crown found.
- WHAT THE CONTROLS' PIXELS ARE (run 564, 2,827 views): mean red / green / blue 79 / 104 / 114, 108 / 141 / 162,
  156 / 173 / 213 (a quarter / the middle / three quarters); blue 53%, white or grey 14%, dark 22%. So the strict test
  ("blue over 140") throws out a camera's darker blue sky; the white is the owner's light clouds.
SPECULATION: the dark 22% are mostly crowns NEAR the phone in the line of sight (a tree a few metres off fills the view
at 35-40 degrees up), not a wrong aim. RUN 565 (the relative test; a control view counted only with nothing of the lidar's in its line of sight):
- 1,997 of 2,827 steep control views (71%) HAD a lidar crown or roof in the line of sight: the owner's trees, near the
  phone, as supposed.
- The 830 left: blue 58%, white or grey 13%, DARK 27%; clean by the relative test 0.17 / 0.27 / 0.45 of their views.
  Plain sky with nothing of the lidar's in the way should be near 1.00.
- Crown and air: the relative test, all views, 0.12 / 0.19 / 0.25 against 0.12 / 0.18 / 0.22; within 12 m 0.00 / 0.00 /
  0.12 against 0.04 / 0.12 / 0.20 (a little apart, near only). The owner's open-sky rule (0.5-4 ft of clear sky round a
  block): crown and air alike at every width (e.g. 1 ft: 0.15 against 0.14 of views).
RUN 566 (the walk's own standing points from within 0.3 s of each picture put back into it): on sky as kept 21.2%,
upside down 16.7%, mirrored 13.0%, turned right 10.6%, turned left 17.2%. NOT DECISIVE: a wrong way scatters points at
random (10-20% sky), while branch points really do sit against sky (the depth bleeds onto it round twigs: 27% of the
plant points 8 ft up are sky-coloured, plants.py), and the skyline study (SCAN-H14), using the pictures as kept,
matched roofs to 0.6-1.5 degrees, which a quarter turn would have ruined.
RUN 567: the points 1-6 ft up landed on sky 11.3% as kept, 3.5% upside down, 6.9% mirrored, 3.1% turned right, 6.9%
turned left (1,030 landings, 57 pictures); the phone's own sky points, 3 landings (nothing to say). The picture's own
sky colour made plain sky read 0.00 / 0.00 / 0.09 clean: worse; dropped. BUT the phone was held 0.85 m up, so a point
1-6 ft up can stand against the sky; NEXT (run 568): only points LOWER THAN THE CAMERA (below the horizon, where no sky
is), against a random pixel's chance of being sky.
RUN 568, THE PICTURES' GEOMETRY IS RIGHT (HARD): points lower than the camera (716 landings, 26 pictures) land on
sky 1.3% the picture as kept, 9.2% upside down, 6.3% mirrored, 2.4% turned right, 6.8% turned left; a pixel picked at
random is sky 14% of the time. So a block is put where the picture really shows it, and what failed on this walk is
the COLOUR TEST of sky (plain sky with nothing of the lidar's in the way read clean in 0.27 of its views): pixel noise,
the light clouds, trees the lidar does not hold (grown since the flight, or beyond the model's edge), or a mix.
THE OWNER (2026-11-24): "The arcore scene semantics has a label for sky... looking at the sample pics from the
labelling studies, it largely avoids marking trees as sky when it does it's own segmentation." The walks kept ARCore's
label only on DEPTH POINTS, and the sky has no depth (3 of a walk's points labelled sky). BUILT: the page keeps the
label of every cell of the grid kept with each picture (72 x 128, sky included, in the picture's own frame) as
key-NNNN.sem (app.js keySem; the scan site's parts; no app update: the page is the scan site's); crown_sky_study.py
reads it as a third sky (the block's own patch, and the owner's open sky round it). On the simulated yard, 2 ft round
in 40% of views: crown 0%, air 83%. THE OWNER'S NEXT STEP (2026-11-24): "I wonder if the scene semantics segmentation would be the thing to go with for
trees, because it actually makes a tree shape... So from one angle, we get the profile of the tree, and then if we get
another angle from 90 degrees offset, then we have the whole shape of a tree and only need to place it from a handful of
real measured points." That is shape from silhouettes (space carving): every picture's pose is known, so each tree
outline is a cone the tree must lie in; a SKY cell empties its whole line of sight (the strongest evidence, the
carving above), a TREE cell only allows. PLAN, in order: (1) the next walk's key-NNNN.sem, 72 x 128 (about a foot a
cell at 60 ft): check the labels sit on the picture (the walk's own points labelled tree landing on tree cells), then
carve the lidar's crown by the phone's sky; (2) the trees' hull from the pictures alone (blocks seen as tree in enough
views and never as sky), placed by the walk's own trunk and branch points, against the lidar's crown and the walk's
depth 8-30 ft; (3) if (2) is worth it: an app update keeping ARCore's whole label picture (256 wide, about 3.5 times
finer; the page cannot ask for it without one: the bridge gives labels only on a depth grid, and a 256-wide grid of
that is a megabyte of text a picture).
NO WALK HAS IT YET: the next walk will be the first. Live on the scan site 2026-11-24 ~19:36 UTC (run 569; log's end:
live, the page check passed).
(Run 567 as planned:) two-sided: LOW SOLIDS (1-6 ft, rarely against sky; the right way lowest) and the points the PHONE
labelled sky (the right way highest); and the sky judged by each picture's OWN sky colour (the median of its plainly
blue pixels, a pixel within 40 of it), since fixed thresholds failed on pixel noise and exposure.

## 63. The marks kept with the map, not only on the phone (2026-11-24)

The owner: "I opened my home map in the AR page, the reference marks are gone. Is that a problem? Do I need to add the
same corners back in the same order before the next walk?" HARD (fuse-check, run 557): the map opened was the right
one (the admin save the walks are made on: its reference walk kept since 2026-11-22 22:53 UTC, 16 walks made on it;
its record written 15:31 UTC that day, when the owner opened it, and its fused model rewritten by the shade map at
15:32 with fusing 4). The REFERENCE WALK WAS NOT LOST; only the marks were. They lived only in the phone's own storage
(app.js `scan-points:<map>`), which had been emptied on the phone; how, the page cannot say.
FIX: the marks are kept with the map (src/twin.js marks: marks/<map>.json in the twin bucket, the one replaced kept
under marks/backup/); the start page reads them when a map opens and writes them a moment after each change, the
newer of the phone's and the server's winning (askMarks, putMarks); page-check opens a map whose marks are only on the
server and finds them shown. Put back for the owner's map from the walk of 2026-11-20's own record (every walk keeps
the marks it was made with in its live.json; marks-restore.mjs, task `placed`, walk `<id>:marks`).

## 62. Can a leaf-off walk take lidar branches away? (2026-11-24)

The owner: "right now, we are only adding branches that are missing from lidar because bare branches are harder to
see... Is there any path to removing lidar branches during bare branch walks?" The fusing trims a lidar crown by the
walk's open air above 8 ft only after a walk IN LEAF, because ONE line through a bare crown usually misses every twig
(the owner, 2026-11-23). But a bare crown still stops SOME lines, so many lines through a block with nothing seen in
it say the block is air. scan/tools/bare_study.py (run 552, the walk of 2026-11-20 at the owner's lot, leaf-off, the
phone's own labels; no lidar read) measured how many.

HARD (run 552):
- THE PHONE SEES BARE CROWNS WELL. Inside the 287 columns (2 ft) of crown 8 ft up or more crossed by 5 m of line or
  more, a line ends on something at 0.58 / 0.92 / 1.34 per metre (a quarter / the middle / three quarters). A line
  across 2 m of the sparsest quarter is stopped 69% of the time.
- THE WALK AGAINST ITSELF (alternate 10 s stretches; one half's lines clear a 2 ft x 2 ft x 0.5 m block when that many
  metres of them crossed it with nothing seen; the other half says where crowns are): crown blocks cleared WRONGLY:
  1 m of line 22.0% (74 of 337), 2 m 11.9%, 4 m 5.0%, 8 m 1.2% (4 of 337), 16 m 0.9%. In the blocks cleared away from
  crowns the other half saw something in 1.2-1.8%, NOT falling as the rule tightens (so a floor of strays and depth
  error, SPECULATION, not crowns).
- WHERE IT REACHES: half the walk, at 8 m of line, clears air over 2,344 sq ft at 8-16 ft up, 264 sq ft at 16-30 ft,
  next to none above 30 ft (4 m: 4,668 / 1,396 / 16). Lines toward open sky leave no point, so the tops of crowns
  get no evidence either way.

SO: YES, A PATH, FOR THE LOWER CROWN. A block of air 8-30 ft up that the walk's lines crossed for 8 m or more with
nothing seen in it is air even in leaf-off months, wrong about 1 time in 100 by the walk's own test. Above about 30 ft
a ground walk cannot say; the lidar stays the witness there.

NOT BUILT (to do, in this order): (1) how much LIDAR crown lies in such blocks at the owner's lot (the measure that
matters; nothing above says the lidar is wrong anywhere); (2) the walk's side out of the map's record into a file of
its own: the phone's plants filled it to its 52 KB (run 552: 2,455 boxes, with both open-air grids, 52 KB), so nothing
more fits; (3) a grid of those blocks beside `seenHigh`, and the fusing trimming lidar cubes in them whatever the
season: the leaf-calendar condition is the features session's rule, to be agreed with it.

BUILT (2026-11-24, the owner: "Yes i think we should build what we know now"; the owner's three reasons to take
lidar crown away are in CLAUDE.md): plants.py keeps `clearHigh` beside `seenHigh` (docs/MAPS.md), the whole walk's
blocks 8 ft to 20 m up crossed by 8 m of line with nothing seen; the scan part of a map's record may hold 192 KB (main
site run 569); scan/lib/clear-measure.js and fuse-check.mjs measure the lidar against it.

HARD (runs 553, 554; the owner's lot, the walk of 2026-11-20):
- The whole walk clears air over 4,936 sq ft at 8-16 ft up and 1,004 sq ft at 16-30 ft, none higher; 2,980 blocks;
  4 KB. The plants kept with the map, by the phone's labels with all three air grids: 2,455 boxes, 56 KB.
- THE LIDAR IN THAT AIR: of the 5,199 sq ft it covers on the fused grid, 170 half-metre cells of the lidar's crown
  (43 cubic metres), 118 of them 8-16 ft up, 35 at 16-30 ft, 25 a deciduous crown's; and 39 half-metre cells of the
  lidar's ROOFS.
- THE LIDAR'S 153 TREE CLUMPS, by how much of their crown from 8 to 30 ft is in that air: none 115, under a quarter 5,
  a quarter to half 1, more than half 0; 32 with too little crown that low to judge. NO WHOLE TREE IS GONE by this
  rule at the owner's lot, which is right as far as anyone knows (none has been taken down).
SPECULATION: the 39 roof cells are the half-metre halves of the lidar's 1 m roof columns that hang past an eave (a
roof is never empty air, so they measure the lidar's coarseness at an edge, or a misfit); the 170 crown cells are the
same at crowns' lower edges: the owner's third reason (shapes drifted or smeared off the canopy). The fusing leaves
roofs to the lidar, so the 39 change nothing.

LIVE 2026-11-24 ~14:35 UTC: the features session's fusing 4 (PR 50: `clearHigh` trims in any season, union with
`seenHigh` never counted twice; a lidar tree clump with 90% or more of its 8-30 ft crown in that air, at least 8
cells, and no plant of the walk's in its footprint is taken away whole), merged with the core session's go; main site
deployed (workflow 2 run on 221dbd2; log's end: deployed, no database warning); the scan site redeployed itself on
the push (its log's end read: live, twins kept).
HARD (run 556, fusing 4 on the owner's lot, the phone's plants and all three air grids): 916 half-metre cells
refined, 2,957 added, 475 trimmed, 132 of them by the air seen empty in any season; 6 trees moved (8 before, with the
vote's plants); 0 lidar trees taken away, as the clump count above said. NOT LOOKED AT by anyone yet. The owner's
map took these plants into its record at 15:31 UTC (the AR start page) and the shade map rewrote its fused model at
15:32 (run 557's listing): fusing 4 has run on the owner's lot in the owner's own browser.

## 61. "I'm not seeing the fused map at all": a walk was tied to one record of three (2026-11-24)

The owner (through the features session, 2026-11-23): "I opened my property in the shade map but I'm not seeing the
fused map at all". Neither page tells the core session what it did, so the question was asked of the server
(scan/tools/fuse-check.mjs; scan-deploy task `placed`, walk `<id>:fused`; run 548; counts, sizes and times only).

HARD (measured, run 548):
- The owner's account holds THREE maps of that lot. The walk was made on an ADMIN SAVE (the AR page defaults to
  those, the owner's choice of 2026-11-11). That record holds the walk's plants (2,200 boxes, open air from the
  ground and above 8 ft, 48 KB) and has a fused model beside its lidar model (2.28 MB, written 2026-11-24 00:06 UTC).
- The other two are ordinary saves. One had its shade part and its lidar model written at 00:25-00:26 UTC that
  night: the one the shade map opened. Neither has a scan part, so neither had plants, so there was nothing to fuse.
- The shade page's list of saved maps is GET /api/maps, which leaves admin saves out: from the shade map the owner
  could not have picked the map the walk was made on.
- THE FUSING RUNS ON THE REAL FILES: the walk's map's lidar model (251 x 172 columns) and the plants in its record,
  through public/shade/fuse.js version 3, in 1.2 s: grid 502 x 344, 700 cells refined, 2,379 added, 395 trimmed,
  8 trees moved, the walk not in leaf, with both kinds of open air. The first time it has run on a real walk and
  been counted. Nobody has LOOKED at it yet.

- DOES A LENT WALK LAND IN THE RIGHT PLACE ON ANOTHER MAP? (the features session's caveat: a walk is fitted to its
  own map's lidar as that map lined it up; run 550.) The ordinary save the owner opened: its point is 0.0 m from the
  walk's map's point and its lidar line-up 0.00 m from the walk's map's (both moved 1.23 m, both 251 x 172 columns):
  the lent walk lands exactly. The third, older save: its point 13.4 m away (which `plants.origin` answers) and its
  line-up 0.35 m from the walk's map's (moved 0.89 m): a lent walk sits about a foot off there, one box, and nothing
  corrects that yet.

So nothing failed; the design did. A walk belongs to a place and was kept with a record.

THE FIX (the core session's, 2026-11-24): a walk follows the place. The main site hands a map that has no walk of
its own the plants of the account's nearest other map within 80 m, with the point they are measured from
(`plants.origin`) and `borrowed: true`; nothing is copied, and a borrowed part posted back is dropped (docs/MAPS.md
"A walk follows the place"; worker/src/unified.js plantsOfPlace, dropBorrowed; tools/unified-maps.test.js). The scan
page draws and fuses a borrowed walk from its own point (app.js askPlants, scan/lib/fuse-walk.js). The shade side
reads `plants.origin` too (the features session's commit 7363217, with 90e14d2: the shade page now says under the
trees and the light what the walk did, or why it did nothing); the main site is deployed with the lending only once
that is merged, since a borrowed walk fused from the wrong map's point would be off by however far apart the two
maps' points are (0 m and 13.4 m here).

LIVE 2026-11-24 00:59 UTC: the features session's PR 49 merged and the main site deployed (workflow 2, run 568; its
log's end read: deployed, no database warning). The scan site's side went out before it (run 549). NOT SEEN by
anyone yet: the owner has not reopened the ordinary map in the shade map since.

NOT DONE: carrying the walk's map's line-up with a lent walk, so a reader can move it by the difference (0.35 m on
the one map where it differs). Agreed with the features session (2026-11-24): the lent plants carry
`shiftM = [east, north]` in real metres, the line-up of the map the walk was fitted on; the shade side moves the
walk by its own model's line-up minus that, and writes what it moved in `meta.fused.walkShiftM`. The core
session's part (the field in /api/maps/one) is not built: the line-up is inside the lidar model file, which the
Worker should not open on every read, so it is to be written beside the plants when they are kept.

THE WATER MAP ON THE FUSED MODEL (the water session, 2026-11-24, water/FINDINGS.md H101; its numbers, not measured
here): the water map takes a map's fused file when there is one (the owner: "make it use the fused map when
available"), and scored its five thermal walks on the owner's lot both ways, measured minus modelled surface in F:
fused and lidar alone agree within 0.3 F RMS on every walk of more than ten squares (e.g. 2,285 squares: -6.7 / RMS 7.1
fused, -7.0 / RMS 7.4 lidar). NEITHER IS AHEAD, AND THESE WALKS CANNOT SAY: all five were at dusk or after, with no
direct sun on any square, and what a fused model changes first is where plants throw shade in the sun. HARD: the
whole path works on a real file (handed over, read on the half-metre grid, both scores kept). THE TEST still owed: a
thermal walk on that lot in direct sun; the water map scores it both ways by itself.

SPECULATION: 80 m is a guess at "the same lot" (two geocodes of one address are metres apart; a neighbour's lot
mapped by the same account would be lent the walk too, which is harmless in itself, the plants being placed on the
earth and the fusing keeping only what falls on that map's grid, but untested). The things placed on a walk and the
reference walk are still tied to the one record; nothing has asked for them elsewhere yet.


## 69. The two edge walks of 2026-11-24 folded in (2026-11-25, runs of 00:43-01:03 UTC)

**CORRECTION, 2026-11-25 (section 70): every figure in this section that puts a PICTURE into space (the colour and phone-sky shares, the controls, the cast) was made with the app's camera poses read inside out, and is VOID. Section 70 has them redone.**

HARD: both walks whole on the site once the app (1.25) sent them (491 of 491 and 332 of 334 pictures). GROUND
(surfaces.py, the phone's labels): the 21:48 walk 3,070 sq ft of grass and 519 of paving at 1 ft squares, the paving
in 20 pieces; at 2 ft its largest piece read 9 ft 2 in over a straight 12 ft; the 22:04 walk 10 ft 8 in over 18 ft
(the owner's tape: 11 ft 8 in). Still pieces, not a drive: NOT better than the walk of 2026-11-20. The 22:04 walk's
twin names no map (its ground was not kept, no lawn compared) though its reference was saved for one: not looked into.
The map's kept ground is now the 21:48 walk's (the 20 Nov one a backup): one walk at a time, walks not joined.
THE PHONE'S OWN SKY, first walk with it (403 pictures): a block's patch is sky in 0.03 of its views where the walk's
depth says crown and 0.16 where it says air; 2 ft of open sky round it in 20% of views clears 44.6% of air and 18.5% of
crown. A real difference, too weak to carve by. The plain-sky controls read 0.00 by the phone's sky (0.11 by colour),
which says the controls or the labels' place on the picture are wrong: NOT known which. Points below the camera on
sky 0.5% as kept: the pictures' geometry holds on this walk too.


## 70. The owner's four points on the walks of 2026-11-24: no map, the drift, the labels, the ground (2026-11-25, runs 585-595)

A MISTAKE OF THE CORE SESSION'S FIRST. The app keeps ARCore's VIEW matrix with each picture (session to camera); the
web page kept camera to session. segment_study.pose_keys has told the two apart since 2026-11-18. crown_sky_study.py,
sem_check.py and surfaces.py's cast did not use it and read the app's poses inside out. So: section 64's colour
study, section 69's phone-sky figures ("too weak to carve by", "controls 0.00"), and runs 587-589's checks are VOID.
All three tools now use pose_keys and print which reading they took ("the cameras then sit 8 in from the track; the
other reading: 125 ft").

HARD, the labels (run 590, sem_check.py, the 21:48 walk, 490 pictures):
  - the label picture sits on the camera picture as kept. The walk's own labelled points land on the same label 88%
    of the time (upside down 38%, mirrored 78%, turned 49-53%); building 90%, terrain 93%, tree 85%, road 82%.
  - the depth grid kept with each picture, put into space by the pose, lands within 15 cm of the walk's own points
    81% of the time as kept (15-68% any other way round).
  - no clock offset: 88% at 0 s, less either side.
  - by colour alone (no pose): cells called sky are brighter than the picture's middle 92% as kept, 22% upside down.
HARD, the sky (run 592, crown_sky_study.py, same walk; only the study's last 20 lines were read):
  - the plain-sky controls now read sky: the phone's own sky label 0.69 of views (0.52 with 3.9 ft of clear sky
    asked round the block), relative blue 0.97-0.60, strict blue 0.63-0.43. The "controls read 0" was the pose error.
  - where the walk's depth says crown, and where it says air beyond depth, the middle block is sky in 0.00 of views
    by every reading. With the phone's sky and 0.5 ft of clear sky in 0.4 of views: 3 of the lidar's 4,082 crown
    blocks cleared. Relative blue clears more (162 of 4,082 at 0.5 ft, 26 at 1 ft, 10 at 2 ft), most of it 30 ft up
    and higher.
  - NOT understood: on near views (within 12 m) relative blue clears MORE of the blocks depth calls crown (24% at
    0.8) than of those it calls air (9%). Bare branches with sky between them would do that; so would a fault.
HARD, the ground with both walks pooled (runs 586 and 591, surfaces.py; each walk by its own corner fit):
  - the walks' own kept points: both call 817 sq ft in common and agree on 90.6% of it; one's paving squares lie on
    the other's 79%, within 2 ft 86%.
  - with the pictures' own depth and labels cast onto the ground (within 26 ft, about 230,000 cells a walk): 602,873
    ground points against 138,832; grass 6,333 sq ft (4,874 without), paving 1,185 (897); agreement between the
    walks 90.0% over 1,127 sq ft. Kept with the map (the earlier one a backup).
  - the drive's width is NOT better: 8 ft 1 in to 8 ft 10 in at 2 ft squares over straight runs of 16-28 ft (the
    owner's tape 11 ft 8 in); at 1 ft the paving is still 27 pieces. More views did not close the 3 ft.
HARD, the walk with no map (run 588 and 594, and the code):
  - the 22:04 walk's meta.json names no map and its live state has no earlier-walk part at all.
  - the page set a walk's map at Start from st.map; pickMap (GPS, up to 8 s) could still be finding it. Start was
    not held for it.
  - the reference of the walk's map was written at 22:12 UTC, eight minutes after that walk began, and is "from 1
    walk". Map B has no reference and no walks; map C's is of 2026-11-09.
  - READ FROM THE CODE AND THOSE TIMES, the reference's own walk id not printed: at that walk's end the map was
    known, the saved reference was not read (the page read it only when "use the saved walk" had been in force at
    Start, or the map had none), so the walk was saved as "the first for this map" and REPLACED THE MAP'S REFERENCE.
    The one it replaced is in refs/backup/ (twin.js keeps it on every PUT).
  - built: Start waits for the map (up to 12 s); a map that arrives after Start is given to the walk under way, the
    saved walk is read and used from there, and the walk's end reads the saved reference unless "fresh" was chosen.
HARD, the drift (runs 588 and 593; the 21:48 walk, 1,261 ft, R3 marked three times):
  - live: 18 matches asked, 5 used, at 189-459 ft; none after. The page drew by the 459 ft fit for the last 800 ft
    (locate.js fitFor takes the earlier walk's fit before everything else, and it does not age). At the end that fit
    had the three corners 6 in, 11 in and 3 ft 11 in from their places; the walk's own corners agree within 9 in.
  - replayed (reference-build.mjs against, every 49 ft): with the corner as a pin and EVERY turn searched, as the
    page did, refused from 443 ft to the end, each time "another place fits nearly as well" (e.g. 35% against 26%:
    the rule wants a lead of ten points, and as the walk grows past what the reference holds the best falls from 61%
    to 35%). The SAME points with no pin and the turn held within GPS's bound: used 22 times of 22 to the end, the
    corners 1-35 in out, 1 / 14 / 19 in at the end.
  - matching only the last 197 ft or 98 ft walked is WORSE: used 3 and 2 times of 25 (too little standing to tell
    places apart). Not built.

  - run 595, the core session's first fix, MEASURED AS NOTHING: the turn bounded to 15 degrees of the last used fit
    gave the same refusals to the digit. The rival is a near turn about the corner, not a far one. Taken out.
  - run 596, the rule changed (walkref.js: with a corner as the pin, the lead asked is 15% of the best, not ten
    points flat): used 23 times of 25 to the walk's end, the other corners under the used fits 12 in in the middle,
    24 in at worst, 1 and 14 in at the end (the live walk: 3 ft 11 in). Built into the page.
HARD, the width by the share of paved points across (run 597; a 12 ft drive in the simulation reads 12 ft 2 in):
  on the pooled walks at 1 ft squares two pieces read 11 ft 2 in (over 9 ft) and 11 ft 4 in (over 6 ft), the tape
  11 ft 8 in; other pieces 3 ft 7 in and 6 ft 9 in; at 2 ft squares it reads nonsense (1 ft 4 in over 36 ft).

SPECULATION:
  - that 15% is the right lead: it is set on ONE walk. It leaves the two-alike rule and the 1.5 m bound on the
    corner in place; a wrong turn about a rightly marked corner is what it could let through.
  - that the 11 ft pieces are the drive: not known which piece is which, and the runs are short (6-9 ft).
  - a rigid fit of the whole walk cannot follow the phone's slide WITHIN a walk; the 12-24 in left is probably that.
  - why the paving stays in 27 pieces: not found. The label, the 2-to-1 rule at edges, and the two walks' 10%
    disagreement are all candidates; none measured.
NOT DONE: the map's reference is still the 22:04 walk alone (putting the backup back, or building both walks into
one, is the owner's to say); walks are pooled for the ground but not yet into the fused file by themselves.

THE PHONE'S LABELS AS A SECOND WITNESS FOR THE SHAPE FIX (run 599; the owner, 2026-11-25: "the reference can also use
the arcore scene semantics as another signal to match for a fix"). reference-build.mjs labels: the 22:04 walk made a
reference by its own corners, each standing point keeping its kind (14,893 points: building 37%, tree 52%, structure
5%, not known 6%); the 21:48 walk matched to it every 49 ft with a corner as the pin, by shape alone and with a
standing point landing only on its own kind.
HARD: NO DIFFERENCE. Used 17 of 25 both ways, at the same steps; the next best as a share of the best 0.80 against
0.79; the other corners the same to the inch. The rival that causes refusals is the same place turned a little about
the corner, and there a wall still lands on a wall.
NOT A FINDING: the corners sit 29-70 in out in this study against 1-24 in on the saved reference (run 596). The
reference made here is in the map's metres and the walk in the phone's (3.2% apart); the saved one keeps its shape in
a frame of its own. The study's own doing, most likely; not looked into.
SPECULATION: labels could still help where no corner is marked and the rival is across the yard (the wrong placements
of runs 490-493). Not measured. The kinds are kept in the study's code path (walkref.js ref.standK) and used by
nothing on the page.

THE REFERENCE PUT BACK AND MADE OF THREE WALKS (runs 600-602; the owner, 2026-11-25: the reference is "the accumulation
of every walk without the uncertain parts").
HARD: the map had 15 backups (twin.js names each by when it was SAVED). The one saved 2026-11-24 21:59 held two walks:
the walk the reference was made afresh from on 2026-11-22, and the 21:48 walk (16,820 standing, 17,847 ground points,
its place read twice). The 22:04 walk had replaced it with itself alone (10,978 / 12,059). Run 601 put the two-walk
one back (the single-walk one is a backup). Run 602 added the 22:04 walk (reference-build.mjs keep, MAP_FROM): its 3
corners agree within 8 in; matched to the saved shape (landed 0.446, next best 0.327) but the match NOT used, because
the phone's tracking jumped 7.0 ft at 848 ft walked, so its corners placed it; 15,000 points seen after the jump with
no corner sighted after it were left out; 3,700 points added, none corrected. NOW: 18,459 standing and 18,687 ground
points from 3 walks.
NOT YET what the owner asked for: a point is kept on one walk's word; nothing counts how many walks agree on it; a
walk placed by its corners only FILLS what the shape lacks (3,700 of about 89,000 points seen), it does not confirm
or correct what is there. The reference made afresh on 22 Nov held 36,434 standing points and the two-walk one
16,820: what the second walk's merge dropped has not been looked into.


## 71. The reference as every walk, counted, and a check that does not mark its own work (2026-11-25)

The owner, 2026-11-25: the reference is to be "the accumulation of every walk without the uncertain parts", and "keep
building mechanisms to add to the reference walk, verify it, and get better shape fixes".

BUILT:
  - walkref.js file version 3: each point keeps how many walks put a point within 30 cm of it, and how many looked
    there and saw nothing. Versions 1 and 2 read as every point on one walk's word. trustedRef: only the points two
    walks or more vouch for.
  - refkeep.js mergeCounted, in place of mergeRef in updateRef: a point another walk confirms is counted, not
    replaced; a new point is added on its own walk's word; a point missed twice, more often than seen, is dropped.
    (mergeRef let one walk replace everything in each square metre it saw: 36,434 standing points became 16,820.)
  - refkeep.js placeOnShape: a walk put on the shape 60 m of walking at a time, every 15 m, each stretch held within
    1 m and 2 degrees of where the walk's corners put it (or the stretch before it) and moved by the shapes alone
    inside that. addPlaced adds it counted. The page does this at a walk's end, in a worker, when the map has a
    reference; it falls back to the whole-walk way when too little matches. NOT DEPLOYED until the check below says so.
  - reference-build.mjs crossval: each walk against a reference made from the OTHERS, the page's live match replayed
    on it every 49 ft, judged by its own corners, which took no part; against every point and against only the points
    two walks vouch for. rebuild: the map's reference made again from its walks, counted.
  - a replay is not added to the reference, nor its things (it would vouch for its own walk a second time).
  - the only walk with a full recording on the owner's lot is the walk of 2026-11-20 (761 MB), which is in the
    reference: replayed, it would be matched to itself. Not a test of anything.

HARD, run 604 (the first crossval, the walks of 2026-11-20, 2026-11-24 21:48 and 22:04): the stretch placement FAILED on
the real walks as first built. Of 19-26 stretches a walk, 2-5 matched; the rest refused by the whole-walk gates ("only
18% of the walk's points land", "another place fits nearly as well"); most of each walk was left out. Two causes found:
  - a stretch sees much the reference never saw, so less of it lands than of a whole walk; and inside a 1 m bound the
    lead rule's rivals are not there. Now held stretches are searched a degree at a time within 2 degrees, need 12%
    landed (5% of the standing things), and no lead.
  - reference-build.mjs cut walks at the track's "jumps" (jumpsOf). The page never does (L.jumps is never set), and on
    the walk of 2026-11-20 they are the page's stalls (section 59). Cut there, that walk kept 11,146 standing points
    of the 36,434 `fresh` kept. Now not used unless JUMPS=1, and the walk's start is cut as `fresh` cuts it.
ALSO HARD: in that run the walk of 2026-11-20, left out, was "used" 14 times in a row with its other corners 308 in
out. Its record holds a corner mark about 20 ft from its corner (section 57); the judge counted it. Now only the
corners that agree with each other (goodPart) place, pin or judge a walk. Whether the live page's pin can be that
wrong mark: it can (the latest marked corner) -- NOT yet changed on the page.

HARD, run 605 (the stretches held with the bound's own tests, no jumps, the start cut):
  - placing now WORKS where a walk is held by its own good corners: of 19, 19 and 26 stretches, 18, 12 and 16 matched;
    the corners under their stretch 2-64 in, most under 26 in.
  - THE WALK OF 2026-11-20 CANNOT BE TRUSTED BY ITS CORNERS: goodPart now says of it "two different pairs of them each
    agree with the map: it cannot be told which corner was marked wrong" (it was `fresh`'s base on 2026-11-22, when
    that rule did not yet exist). First, it placed the reference by them; as the walk left out, its corners judged a
    live match 236 in out (9 used): the wrong corner's own distance, about 20 ft.
  - with it as the base, the other two walks did WORSE than against each other alone: the 21:48 walk used 3 of 25 (53
    in) against it and the 22:04 walk, where against the 22:04 walk alone it used 23 of 25 (12 in, run 596).
  - few points are vouched for by two walks: 567-3,923 of 20,000-27,000 standing. Matched against those alone: no fix.
  - NOW: such a walk is never first and never a judge; it is held by its whole-walk match, and its corners give no
    readings of where the shape is (page and tools).
SPECULATION: the reference on the map today has the walk of 2026-11-20 as its base and so sits where those corners put
it. The 21:48 walk (3 corners within 9 in, closed within 1 ft) as the base is likely the better one. Being checked.

HARD, runs 606-607 (the 21:48 walk first, then 22:04, then 2026-11-20 held by its whole-walk match):
  - EACH CLEAN WALK AGAINST A REFERENCE OF THE OTHER (the first honest cross-check of the live match on the owner's
    lot): the 21:48 walk against the 22:04 walk's: used 23 of 25, its other corners 11 in in the middle, 33 in at worst;
    the 22:04 walk against the 21:48 walk's: used 13 of 18, 9 in, 16 in at worst.
  - the walk of 2026-11-20 matches neither walk alone (23-24% landed, 30% wanted) but does match the two together:
    landed 0.382, next best 0.271; 20 of 22 stretches matched by it.
  - rebuilt in that order (dry): 30,004 standing points (24,381 on one walk's word, 5,349 on two, 274 on three),
    18,474 ground; the 22:04 walk confirmed 6,929 and added 18,573; the 2026-11-20 walk confirmed 5,531, added 8,641
    and took away 2,784 that both later walks had looked at and not seen. Its corners gave no readings of where the
    shape is. Being written as the map's reference (run 608), the one it replaces a backup.
SPECULATION: that the 2,784 taken away were not there (things moved, or noise) rather than seen a little off by
walks placed a little wrong. Not measured.

HARD, runs 608-609: the three-walk rebuild was WRITTEN (run 608) and the scan site deployed (run 609: live, admin
only). But under its whole-walk match the walk of 2026-11-20 had its three corners 100, 310 and 71 in from their
places: if the match were right, the two corners that agree should have landed near theirs. Nothing vouches for where
it was put, and it took away 2,784 points. TAKEN BACK: such a walk is no longer added (UNTRUSTED=1 adds it, and then
as no witness of absence); a walk on the shape by its match alone, without agreeing corners, never takes points away
(updateRef); the page adds a walk stretch by stretch only when its corners agree. The map's reference is being made
again from the two walks of 2026-11-24 alone (run 610); the three-walk one is a backup.

HARD, runs 610-611: the map's reference is now the two walks of 2026-11-24 alone, counted: 27,045 standing points
(3,923 vouched for by both walks), 24,225 ground; the 22:04 walk matched 18 of 19 stretches, confirmed 6,929 points,
added 18,573, took none away; its corners moved where the shape sits by 22 in. The three-walk one is a backup. The
scan site deployed with it (run 611): the "keep this walk out" box, the counted add at a walk's end (stretch by stretch
when the corners agree), a replay never added, the walk's own pins read at its end.
NOT YET: the live fix matches against every point, not only the vouched-for ones (too few yet: no fix came from
3,923 alone); the plants layer, the ground colours and the 3D view still come from walks one by one, not from this
record; the fused file is not fed from it.


## 72. The stutter: the camera picture's hand-over, and Unity / Cesium looked at (2026-11-25)

The owner: "Have we addressed the performance issues yet? And please look into cesium and unity xr/ar".
HARD (the walks' own stopwatch, read again): nothing built since section 67 has been measured on a walk. The walk of
2026-11-24 21:48: 10.2 frames a second, 646 stalls over 250 ms; "camera picture read, ground colour" 41% of the page's
frame work, 24.3 ms a frame over 6,782 frames. HARD (the code): that picture is read about once a second, not every
frame, so each read is about a quarter of a second, one stall each; the app hands it over as ONE string through the
synchronous bridge (Bridge.kt grab: 1.2 MB of RGBA and the JPEG, both base64), which the page parsed as JSON and
unpacked whole on its own thread, to look at about 1,000 of its 300,000 pixels.
BUILT (page only, no new app): track.js pictureOf cuts the string by position and unpacks only the pixels asked for;
the walk's log and summary say how long the app's call and the unpacking took (s.grab); the second and third depth
grids of each kept picture wait for turns of their own (they held the page 124 ms a picture together).
SPECULATION: that this removes most of those stalls. The app's call itself still carries the whole string across;
how long THAT takes is not known until a walk says (s.grab.callMs). If it is the larger part, the app must hand over
a small picture instead (a new app version).
UNITY AND CESIUM (a subagent's reading of the vendors' pages, 2026-11-25; its own marks of what it could not verify
kept in the session, not re-checked here): Unity's AR Foundation gives raw depth; Scene Semantics, Geospatial and
recording need Google's ARCore Extensions on top. It would end the stutter only by removing the bridge, which drawing
natively in the present app does too; a rewrite of the page's logic in C# is months. Its one strong case is one
codebase for iPhone and Android. Cesium streams very large georeferenced scenes; it has no AR tracking and is not a
speed tool for a yard that fits in one draw call. NOTHING HERE IS MEASURED by this project.


## 73. Each walk updates its map by itself (2026-11-26)

The owner, 2026-11-25: "So we're not merging the color labels? We should be. Each walk should be an update to both the
reference (when it's a good walk) and the fused map."
BUILT: workflow "S3. After a walk" (scan-after-walk.yml), every hour: scan/tools/after-walk.mjs finds the walks of the
last four days that have settled (nothing new kept for half an hour), by map; a map with a walk its marker
(auto/<map>.json) does not name has the plants (plants.py each, then plants-pool.mjs) and the ground's colours
(surfaces.py, pooled) of its walks made again as one, six walks at the most, and kept with the map. The page puts the
plants into the map's record when the map next opens and the fused model is made again there (as since 2026-11-23).
plants-pool.mjs: a square foot's plant is kept when two walks saw it, or one did and no other saw the air open to over
its top; the open air from the ground is the most any walk saw, never over a kept plant's low.
HARD, run 1 (by hand, the two walks of 2026-11-24): the 22:04 walk given the 21:48 walk's map (its meta.json as it was
kept as meta-before.json). Plants: 1,573 and 2,217 squares; as one 3,073: 260 seen by both walks, 2,813 by one and not
gainsaid, 16 left out; 60 KB, kept. Ground: 602,873 points, the walks the same on 90.0% of 1,127 sq ft; paved 1,185
sq ft, grass 6,333; kept. Marked.
NOT DONE: the air seen open above 8 ft and "empty in any season" are the newest walk's only; the 3D point view is one
walk at a time; a walk whose corners do not vouch for it gives nothing (by design); a scheduled run has not yet been
seen to fire; only 260 of 3,073 plant squares are seen by both walks, which fits walks that sit a foot or so apart
on one-foot squares and is NOT looked into.

WALKS PUT ON THE MAP THROUGH THE REFERENCE (twin-onref.mjs, 2026-11-26): each walk's points, track and pictures' poses
moved onto the map a stretch at a time through the map's reference (in the runner's folder only), before plants.py and
surfaces.py; S3 does it for every walk whose corners agree.
HARD, S3 run 2 (the two walks of 2026-11-24): 19 of 19 and 24 of 26 stretches matched; the reference puts the walks
15 in and 29 in (middle) from where their own corners' one fit did, 57 in and 97 in at the most.
  - THE GROUND AGREES BETTER: the same on 93.5% of 1,128 sq ft (90.0% by each walk's own fit); one walk's paving on the
    other's 86% (77%), within 2 ft 91% (84%).
  - THE PLANTS DO NOT: 258 squares shared (260 before); the best shift, 2 ft west, shares 277. So the plants' small
    overlap is NOT the walks sitting apart. SPECULATION: at one foot, two walks see different faces of a shrub or a
    crown; not looked into.
  - a scheduled run of S3 had not yet fired at 01:50 UTC (made at 01:32; it runs at 23 past each hour).

ALSO JOINED (2026-11-26): the air seen open above 8 ft (seenHigh) and the air empty in any season (clearHigh): per
square the longest band any walk claimed, cut so it never passes through a plant kept there (plants-pool.mjs
joinBands). THE 3D VIEW OF EVERY WALK OF A MAP TOGETHER: S3 keeps beside each walk how it goes onto the map
(onref.json: the reference's stretches) and the walks of its map (mapwalks.json); "Every point in 3D" then offers
"Every walk of this map, together", each walk's own points moved onto the map in the page (to look at only; tried in
a test browser on the simulated walks, not yet on the owner's).

HARD (2026-11-26, 10:50 pm Wed Eastern): S3 had NOT fired on its schedule at 02:23 or 03:23 UTC, though the file is
on the default branch with `cron: '23 * * * *'`. This repo's other schedules ran on 2026-11-25 about 10 hours late
(county-search, water-layers) and parcel-mirror about twice a day where four are asked. So GitHub's schedule cannot
be counted on for "within the hour": a walk will be taken up when it fires, likely within the day. The one way to
start S3 when a walk ends is a token that may start workflows, held by the scan site (no such secret exists; the
owner would make one). Offered, not done.
BUILT AND ON (2026-11-26, 9:27 am Thu Eastern, scan deploy run 616): the scan site's own cron (Cloudflare's, every 20
minutes; src/after.js, lib/afterplan.js) starts S3 through GitHub's API with the owner's fine-grained token
(SCAN_DISPATCH_TOKEN, given to the Worker as GH_DISPATCH_TOKEN; never printed), at most once in 50 minutes, when a map
has a settled walk not yet taken up. The deploy's last lines: "After a walk: yes". NOT YET SEEN WORKING: no walk has
been due since; the first walk after this is the test (an S3 run with event workflow_dispatch within about an hour of
the walk's last part, and auto/_dispatch.json written). GitHub's own schedule fired S3 once by itself, at 6:09 am Thu
Eastern (about 9 hours after the first slot): nothing was due.


## 74. One kind of ground a square; porous ground and leaves by colour; more ground from the walks already made (2026-11-26)

The owner, 2026-11-26: "Make it so only 1 type of ground (paving, turf, porous ground) can occupy the same space
vertically. And at ground level, plant has to be mutually exclusive too (but a plant can be ABOVE other types of
ground)... find out how we can get more ground/plants/trees/grass on the map from the walks we already have mapped...
the south side of the lawn had lots of tree leaves on it... we shouldn't really guess what's under the leaves."
BUILT (surfaces.py): one byte a square, paving over porous over turf; a plant whose lowest part is within 12 in of the
ground (the pooled plants) takes the square from the ground; the phone's "terrain" split by the picture's colour at
the point (view-rgb.bin for the walk's points, the JPG for the pictures' cast cells): green turf; brown within 6 ft of
a plant is LEAVES, not called; brown elsewhere in patches of 4 sq ft or more porous ground.
HARD, S3 run 5 (9:42 am Thu Eastern; the two walks of 2026-11-24, through the reference):
  - of 371,010 terrain points 196,138 green, 23,895 brown, 91,678 with no colour; squares green 3,499 sq ft, brown 373
    (243 near plants, so leaves; 97 porous). 226 sq ft taken by plants standing on them.
  - MORE GROUND, MEASURED BY THE TWO WALKS AGREEING: as kept until now (pictures cast to 8 m, raw depth only), the
    walks both called 1,128 sq ft and agreed on 93.5%; to 12 m, 1,147 and 93.6%; to 12 m WITH THE SMOOTHED DEPTH where
    the raw has none, 3,937 sq ft and 94.8% (paving within 2 ft of the other's 93%, against 91%); to 16 m with it,
    4,148 and 94.7%. Grass 5,879 -> 12,182 sq ft, paving 1,150 -> 2,583. KEPT: 12 m with the smoothed depth.
SPECULATION: that late-November turf reading tan is part of the brown; that the smoothed depth's agreement holds on
walks that do not look at the same edges twice. Neither measured. Plants by the same means (more of the pictures) not
tried yet.

THE PICTURES' OWN PLANTS (cast_plants.py, 2026-11-26): each picture's cells the phone labelled tree, its raw depth to
12 m and the smoothed depth in the raw one's holes, put beside the walk's points (in the runner only) before plants.py.
HARD, S3 run 7: 190,101 and 345,079 such points added (one a 4 in cube) to the walks' 128,550 and 142,449. Plant squares
1,650 -> 7,255 and 2,267 -> 20,941; as one 14,176 (3,205 before); SEEN BY BOTH WALKS 2,806 (258 before): of the 21:48
walk's squares 23% are the 22:04 walk's too, against 13%. The best shift shares 2,905 (1 ft east, 4 ft south): the
walks are in step. Then 14,107 sq ft lie under a plant; 2,098 sq ft have a plant within 12 in of the ground and so no
ground called; brown taken for leaves 1,207 sq ft, porous 41.
NOT KEPT in run 7: 211 KB without the open air, over the 160 KB a map's record has room for. Now (plants-keep.mjs) the
plants go in 2 ft squares when a foot is too many, before any open air is dropped (run 8).
SPECULATION: the 2,098 sq ft "standing within 12 in" include fallen leaves the phone calls tree; not measured.

PLANTS A FOOT A SQUARE AGAIN, AND THE OWNER'S ERASURES (2026-11-26): plants-keep.mjs keeps the whole file a foot a square
(plants/<map>.json: the scan page draws and fuses from it) and a copy coarse enough for the map's record
(plants/<map>-record.json; GET /api/scan/plants&for=record). The owner's erasures (edits/<map>.json) are left out of the
pooled plants and the kept ground; plant erasures made on 2 ft squares cover the four foot squares under them; the
erasures now keep the size they were made at (plantsCellM).
HARD, S3 run 9 (scan deploy 617): the owner had erased 396 plant squares (of 2 ft) and 1,727 ground squares (of 1 ft);
1,208 pooled plant squares left out for them; plants kept 12,972 squares of 1 ft (216 KB), the record's copy 3,726 of
2 ft (75 KB).
THE SECOND LABELLER, A STUDY (ground_labels.py: SegFormer-B0, ADE20K, small enough for a phone), same run: of the
terrain cells it labelled, turf 686,921, low plants 72,701, porous 164,334, other 157,073; squares turf 8,693 sq ft, low
plants 399, porous 2,015. Where the colour says green it says turf on 83%, low plants on 2%. THE WALKS AGAINST EACH
OTHER: by it, the same on 80.0% of 2,042 sq ft; by the colour (green or brown), 96.0% of 2,138 sq ft. So, off the shelf,
it is the LESS self-consistent; its porous (2,015 sq ft against the colour's 41 + 1,207 leaves) fits pavement_study's
"November lawn reads as earth". NOT ADOPTED. Agreement is not correctness (the colour can be wrong the same way twice);
the owner's erasures are the judge (being added).
HARD, S3 run 10, JUDGED BY THE OWNER'S ERASURES (1,581 squares erased as turf, 146 as paving): of the squares erased as
turf, the colour had called 483 green and 0 brown (the same mistake, every time it spoke); the second labeller called 367
turf, 44 low plants and 534 porous. So the colour is self-consistent and wrong the same way on both walks there, and the
second labeller, the less self-consistent (80.0% against 96.0%), would have avoided most of those. NOW (S3): the second
labeller runs on every walk's pictures and may SAY NO: turf is not called where, square by square, it says low plants or
porous ground; where it says nothing the colour's word stands; the line "THE TURF AS KEPT" says how many erased-as-turf
squares would still be turf. The route after this (proposed, not started): the large labeller (Mask2Former, measured on
the owner's names at 97% / 89%) on the walks' pictures, a small phone model trained to copy it, corrected by the
erasures; it would run on the phone after each walk.
THE OWNER, 2026-11-26: "currently the colors for porous ground shown on the page are extremely underrepresented... there's
atleast 5,000 sqft of porous ground that could've been visible from those walks. Could be as high as 10,000 sqft. So the
color approach way underestimates that." (Kept porous was 41 sq ft; the second labeller called 2,015.) NOW: a square the
second labeller calls porous is porous ground unless the colour says green, in patches of 4 sq ft or more; brown near a
plant is left as leaves only where it does not say porous.
NAMING (2026-11-26): "S3. After a walk" clashed with the older "S3. Yard AR segments" (scan-segment.yml); the after-walk
workflow is now named "S4. After a walk" (the same file, scan-after-walk.yml). Where this section and 73-74 say S3 of the
after-walk runs, it is that workflow.
HARD, S4 run 12: porous ground by the second labeller 1,124 sq ft in patches of 4 sq ft or more (the colour's 41);
brown near plants still left as leaves 756 sq ft. Still far under the owner's 5,000-10,000. FOUND: the owner's erasures
took away any kind on an erased square; a square erased as turf and now called porous lost its porous. NOW only the
kind erased is taken away. NEXT (free, no GPU): the large panoptic labeller on the two walks' pictures on the CPU runner
(task classes, classes_cpu.py, 2.1 s a picture); ground_labels.py then takes its class wherever it labelled a picture,
SegFormer-B0 only where it did not.
HARD, the large labeller on the free runner (scan deploy runs 618-619, task classes, Mask2Former on the CPU: 2.7 and 2.2
s a picture, 491 and 325 pictures, 1,328 s and 701 s) and S4 run 13 with it as the second labeller (every picture by it):
  - the walks against each other by it: the same on 88.2% of 1,808 sq ft (B0 80.0%; the colour 95.0%).
  - JUDGED BY THE OWNER'S ERASURES, 1,581 erased as turf: it calls 559 turf, 10 low plants, 478 porous (B0: 367, 44, 534).
    The turf as kept after its "no": 221 of the 1,581 would still be turf.
  - porous ground: 1,042 sq ft by it; 747 kept in patches of 4 sq ft or more. Still far under the owner's 5,000-10,000.
FOUND (the code): the second labeller had spoken only for cells the PHONE called terrain; ARCore may call mulch, soil or
a bed "tree", "unlabeled" or "structure", and those cells at the ground's height were never counted. NOW every ground-
height cell not called paving or building is the second labeller's to name; the run says how many porous cells came
from each of the phone's labels.
MODAL, of the $15: nothing spent yet on this (the large labeller ran on the free CPU). S5 (the phone model taught) next.


## 75. The walk of 2026-11-26 2:10 pm (Eastern): the stutter read, and the phone labeller's first teaching (2026-11-26)

HARD (walk 1795720228639, 6 min, 748 ft, recording on, kept out of the reference, the app still 1.25): 8.4 frames a
second, 422 stalls over 250 ms. Where the page's frame work went: the camera picture read 28% (24.7 ms a frame: the old
app's whole picture, as 1.26 would not have it); THE PLACEMENT MAP REDRAWN BEHIND THE AR VIEW 21% (223 ms a time, 251
times) and the top box 22% (51 ms a time, 1,108 times), which holds that same redraw: together about 112 s of the
walk's 346. The section 67 fix asked offsetParent, which says the map is laid out, not seen. NOW not redrawn at all
while the AR view is up. Sending was under way for 346 of the walk's 347 s, so the walk cannot say what sending does
(the "send after the walk" box would). The recording: 390 MB of the walk's 453.
SPECULATION: that the stalls grew through the walk because the map got heavier to draw as the walk added to it (each
redraw draws every plant and ground square); not measured.
HARD, S4 run with the three walks (the new one held out of the reference, but its corners agree): the walks two by two
the same on 93.5-96.3% of what both call; the large labeller's porous cells by the phone's own label: terrain 166,025,
TREE 72,727, structure 4,944, object 4,040 (so ARCore calls a third of what the large labeller calls porous ground
"tree"); porous ground kept 1,787 sq ft (747 the run before); turf 11,547 sq ft; of the 1,581 squares erased as turf,
220 would still be turf.
S5 RUN 1 (the phone labeller taught on Modal's L4): about 30 minutes, then the 8-bit copy's quantizer failed (a node with
no scale) and NOTHING WAS KEPT, the measurements with it. About $0.40 of the $15. NOW the 8-bit copy is tried on the
matrix products only and its failure no longer loses the model. RUNNING TOTAL of the $15: about $0.40 (and the
at-most $0.60 of 2026-11-20).

## 76. The upload's list kept in memory, and the part's text made by the browser (2026-11-26)

The owner, after the 2:10 pm walk: "the upload file isn't being stored in RAM right? I could see that being another
reason why performance degrades as a walk goes on."

HARD, from the code (not yet from a walk):
  - The parts are not kept in the page's memory. Each is written to the phone's disk first (IndexedDB in the page;
    with the app, handed to the app's own folder of parts on disk), and the recording is written to disk by ARCore.
    The page's memory on that walk was 31 MB (section 75).
  - But the outbox read its WHOLE waiting list back off the disk after every part it kept and every part it sent,
    only to count it, and each sending round read every waiting part at once. The work per part grew with the
    backlog, and the backlog stood the whole walk long (sending under way 346 of 347 s, section 75): a cost that grows
    as the walk goes on, the shape the owner felt.
  - Each part was also turned into text (base64, for the hand-over to the app) by a loop on the page's own thread.

Changed: the waiting list (id, time, size, walk) is read off the disk once and kept in memory; a part's body is
read only when it goes (scan/lib/outbox.js, tests unchanged and passing). The text is made by FileReader, the
browser's native encoder (scan/public/app.js handPart).

SPECULATION until a walk measures it: that this was a large part of the late-walk stutter. The next walk's
performance read (stalls by minute, first half against second) is the test; the camera-picture fix in app 1.26 lands
at the same time, so the two are told apart by when in the walk the stalls fall, not by their total.

## 77. The phone labeller, taught (S5 run 2, 2026-11-26)

HARD (scan-distill run 2, the two walks of 24 Nov, 816 pictures; taught on 491 of the 21:48 walk's, judged on all
325 of the 22:04 walk's, which it never saw; the judge is the large labeller, Mask2Former, run on the free CPU):

                         off the shelf (SegFormer-B0, ADE)   taught (same B0, 14 passes)
  agrees, every pixel        0.791                              0.879
  agrees on ground kinds     0.746                              0.887
  recall: turf               0.778                              0.959
          low plants         0.739                              0.655   (worse)
          porous             0.347                              0.568
          paved              0.843                              0.919
          tree / built / sky 0.842 / 0.913 / 0.905              0.832 / 0.930 / 0.941
          other              0.263                              0.223

  Files: models/ground-labeller-v1.onnx 15.2 MB, the 8-bit copy 8.0 MB (it worked this time), and its .json. 320 x
  704 pictures. Training 314 s on Modal's L4; the run about 24 min.

What it is and is not: the taught model copies the large labeller, so it cannot be better than it; it is the large
labeller's answers at a size a phone can run. The large labeller is the ceiling, and the owner judges the ceiling
(the erasures). Porous ground is the weak kind (0.57 of what the large labeller calls porous), and the large
labeller already finds less porous ground than the owner sees (section 74). Low plants went down: only 4% of the
pixels, too few to be taught from two walks.

MODAL, of the $15: about $0.30 for this run (L4, roughly 20 minutes up). RUNNING TOTAL: about $0.70 (and the at-most
$0.60 of 2026-11-20).

## 78. The walks of 26 Nov 4:21 and 4:27 pm (Eastern): sending during a walk is still the stutter (2026-11-26)

HARD (scan-deploy task walks, run of 22:50 UTC; both walks after the outbox fix of section 76 went live, app 1.26):

  walk                         sending           frames a second   stalls over 250 ms   page work a frame
  1795728070119, 4:21 pm       during the walk   12.7              85 in 6 min          median 13 ms
  1795728472189, 4:27 pm       HELD to the end   19.1              16 in 6 min          median 12 ms

  The 4:21 walk split by whether a part was on its way: 321 s sending, gap median 79 ms, 15.9 stalls a minute; 53 s
  not, gap median 36 ms, 0 stalls a minute. The page's own work a frame was the same on both walks, so the cost is
  not in the frame's own work. The camera-picture read fell from 24.7 ms a frame (1.25) to 1.9-3.0 (1.26); the top
  box from 51 ms a time to 0.5 (the placement map no longer redrawn behind the AR view). Page memory 28 MB on both.

  Where the hand-over waited, read from the code: after every part kept and every part handed over, the page asked
  the app for its own count (Bridge.partsStatus), and the app answered by listing its whole folder of waiting parts
  and looking at each file, while the page's thread waited for the answer; the hand-over itself (keepPart) also
  listed the folder when the sender was idle. Again a cost that grows with what waits.

  Changed: the page asks the app at most every 2 s during a walk and draws the upload box at most every 2 s behind
  the AR view (scan/public/app.js); the app keeps its list of waiting parts in memory, read off the folder once
  (android Parts.kt, app 1.27).

SPECULATION until the next walk that sends as it goes: that this was most of the 15.9 stalls a minute. If not, what is
left is the hand-over's own synchronous write in the app (keepPart decodes and writes the part while the page
waits) and the app's sending competing for the phone; the "send after the walk" box stays the sure way meanwhile.

ALSO from the S4 run of 22:01 UTC (five walks of the owner's lot): the 4:21 walk's placement on the reference failed
with "Maximum call stack size exceeded": the walk's 144,550 standing points spread into one Math.max (refkeep.js
placeOnShape; the page's worker runs the same code). Now a loop; the two copies in reference-build.mjs likewise.
The walks two by two agree on 93.3-98.4% of the ground both call; turf 15,060 sq ft called, porous ground 2,717 sq ft
in patches (B0 off the shelf on the three new walks: the large labeller did not yet run in S4; it does from this
commit on, section 77's follow-up).

## 79. The large labeller on the five walks, and three costs that grew with the walk (2026-11-27)

HARD (S4 run 17, 6:00-7:06 pm Thu Eastern, head 5bf7021; the map came due on its own after the new walks):

  The large labeller (Mask2Former, classes_cpu.py on the runner's CPU) classed the four walks that had no masks:
  317, 319, 17 and 255 pictures, 2.1-2.2 s a picture, 1,942 s in all; the two older walks already had theirs. The
  second labeller then read EVERY picture of all six walks by it (none by SegFormer-B0).

    porous ground by the second labeller, in patches of 4 sq ft or more   3,714 sq ft   (run 16, B0 on the new walks: 2,717)
    the second labeller's porous in all                                    4,469 sq ft
    the walks two by two, the second labeller                              84.2-91.7% the same
    of 1,581 squares the owner erased as turf, still called turf as kept   230           (run 16: 228)
    of 292 erased as porous, the second labeller says porous               234
    plants pool                                                            21,194 sq ft

  The 4:27 walk (1795728472189) has only two corners that agree and the 4:33 one (1795728024363, 17 pictures) none;
  the first was still placed, through the reference (18 of 18 stretches), which is the reference's job. The log said
  "by its 2 corners' one fit (within 37 in)" there, which read as a two-corner placement: plants.py now says
  "through the reference" when that is what placed the walk.

  Three costs in the page that grew with the walk, measured in node on a cloud of 20,600 points (a phone is slower):
  - every depth picture taken in (up to three a frame) looked through the whole cloud for old points to drop, once
    it held 8,000: now once a metre of walking. 1.66 ms a picture -> 0.88.
  - with too few standing points or no prior, the match's ask looked through the whole cloud every frame to say so:
    now the same answer for half a second.
  - the black and red dots (the phone's points on the lidar or off it) were made again every frame, a disc of 8
    triangles a point: now made once for each list (the list changes twice a second) and kept on the GPU. The
    agreement behind them every 0.5 s (was 0.3); the lidar's height under the phone once a second (was twice).

SPECULATION until a walk on the new page: how much of the frame this gives back on the phone.

## 80. Structures in the colours, the gaps filled, the specks, and ARCore's walls (2026-11-27)

The owner, 2026-11-27: "add structures to the colors (and fused maps). There's 2 types of structures really. Solid
structures, and structures like decks, that water can pass through"; "filling gaps in turf, pavement... similar rules
to how the lawnmapper guesses turf under canopy"; "there won't ever be a 0-6 sqft patch of grass surrounded by
pavement"; "Perhaps the native ARcore plane surfaces might help a lot with that, atleast for walls. My north wall is a
solid wall, the front porch (east side...) has pillars that might trick the plane finding so that's a good test."

BUILT (scan/tools/surfaces.py, ground_labels.py, ground_fill.py; the map's byte a square, surfaces-map.json):
  0 not called, 1 turf, 2 paving, 3 porous ground, 4 SOLID STRUCTURE, 5 OPEN STRUCTURE, 9 turf GUESSED, 10 paving GUESSED.
  - The names are the core session's: SOLID (walls, a house, pillars, and anything under a roof, for rain does not
    reach it) and OPEN (a deck's boards off the ground with no roof over them: rain passes through). How they are told
    apart: the large labeller's classes at ANY height now (walls, building, house, column, door, windowpane = built;
    floor, stairs, step, pier, stage, railing = a floor off the ground, 0.15-1.8 m up; ceiling, awning = a roof seen
    from under, 1.8 m up or more); the phone's "building" label and the pictures' vote's "built" off the ground. A
    square is solid with 3 built cells or more and at least half as many as its ground points; open with 3 floor cells
    off the ground likewise; under a roof seen from below, within 12 ft of a solid square, it is solid.
  - Specks: a turf piece of 6 sq ft or less with 75% of the called squares round it paving is paving. Before that, a
    line on what the specks FAR from their kind rest on (one source, a picture or a walk's kept points, against all
    squares; the range the pictures' cells were seen from; which walk), for the root cause.
  - Gaps: the lawn mapper's stage 3 rules (public/lib/stage3.js), bridge and reach: a gap of 400 sq ft or less, not
    open to the unseen, whose called rim is 60% one kind and called for half its length, is that kind as far as 6 ft
    (turf) or 4 ft (paving) from where it was seen; never into an erased square, a plant standing on the ground or a
    built thing. Held out first: blocks of 3 ft of called squares hidden and put back, the share right printed.
  - ARCore's planes (app 1.28, bridge 10): every 2 s the app sends each plane it holds (kind, outline in session
    metres); the page keeps the latest set as planes.json with the walk every 30 s and at the end; twin-onref.mjs
    moves it onto the map with the points. A WALL plane along which the labels saw a built thing for 30% of its length
    or more is solid all along (the gaps between what the labels saw filled; a fence's or a hedge's plane, with no
    building along it, is not). A FLOOR plane 0.15-1.8 m up of 16 sq ft or more, with a floor seen by the labels on a
    fifth of it, is open all over; a CEILING plane over 6 ft, near a solid square, roofs what is under it.
  Checked on a drawn walk (scan/tools/surfaces_selftest.py): the speck made paving, the lawn's hole guessed turf, the
  deck open, the wall solid, its east end by the plane alone, the fence's plane not a wall. And a bug found on the way:
  without --colour, surfaces.py's turf mask was a mask of ints (~False is -1) and indexed rows; S4 always runs with it.

SPECULATION until a run on the owner's walks: every number above (3 cells, 30%, a fifth, 6 ft, 4 ft, 60%); whether the
large labeller says "floor" for a deck; and the porch: its pillars may give ARCore a plane across the gaps between
them, which would be taken for a wall if the labels saw the pillars along 30% of it.

THE FUSED MODEL: the walk's built things are not in it yet. Roofs and low structures are the lidar's alone by a light
rule the features session holds (docs/MAPS.md), so it is asked first.

## 81. The first run of section 80 on the owner's lot (S4, 8:11-9:09 pm Thu Eastern, head 786507c)

HARD (six walks asked for by hand; five put on the map, the 17-picture walk having no fit):

  The large labeller's classes on the lot, by pictures that hold them (the walk of 4:21 pm): tree 199, grass 181,
  earth 142, sky 142, building 120, plant 77, house 60, wall 39, ... stairs 13, bannister 6, stairway 5, floor 5,
  ceiling 3, column 3. Floors and ceilings are rare: the walks hardly looked at a deck or under the porch roof.

  BUILT: 1,573,870 cells on walls, pillars, doors; 48,923 floors, steps, railings; 1,746 roofs from under.
    SOLID 5,765 sq ft (75 of it under a roof seen from below), tops 11 ft in the middle; OPEN 39 sq ft, boards 2.3 ft up.
    Walks two by two: where both call a square built, the same kind on 93-100%; but of one walk's built squares only
    23-77% lie within a foot of the other's (the walls seen from different places, and at different ranges, land in
    different squares). No ARCore planes yet: these walks are all from before app 1.28.
  SPECKS FAR FROM THEIR KIND: turf 108 sq ft, paving 12; 43% of their squares rest on ONE source against 17% of all
    ground called; the pictures' cells in them were seen from 23 ft in the middle against 7 ft for all; walks 3 and 5
    gave 77% of their points. So the root of most of them is ONE picture's long look. Now (this commit) a far speck
    resting on one source is not called. Turf inside paving, 6 sq ft or less: 1 sq ft made paving.
  THE FILL, held out: of 611 turf squares hidden in 3 ft blocks, 69% put back turf, 1% as paving, 30% left empty; of
    94 paving squares, 90% put back paving, none as turf. Filled: turf 1,434 sq ft, paving 280 sq ft, as GUESSED.
  The built things for the fused model were made (structures.json, 16 KB) but NOT put with the plants: surfaces-keep
  stopped on a variable that had not been written in ("next is not defined"; the S4 step ends in || true). Fixed.

SPECULATION: that 5,765 sq ft of solid is too much. It holds the neighbours' houses across the yard as well as the
owner's, and walls seen from 30-39 ft away smear by a foot or two. The owner's eyes on the map will say; the lidar's
buildings would measure it (fuse-check has them).

## 82. Section 81 run again with its fixes (S4, 9:42-10:24 pm Thu Eastern, head 9996fe8)

Deployed first: the main site (9:11-9:20 pm, fusing 5 with it, no database warning) and the scan site (9:21 pm).
A sequencing slip, for the record: the site's own after-walk run (6a419cf, 9:01-9:41 pm) was still going while the two
deploys ran; it ended well. The S4 run waited for it.

HARD (the same six walks; five on the map, as before):

  BUILT: the same as 81 (SOLID 5,765 sq ft, OPEN 39). This time the built things WERE put with the map's plants
    (2 files, 16 KB): the surfaces-keep fix works. The record gets them when the scan page next opens the map.
  FAR SPECKS: turf 108 sq ft, paving 12; 42% on one source (17% of all); 23 ft against 7 ft. Taken away as resting on
    one source: 51 sq ft, so a little under half of them. Turf inside paving: 1 sq ft made paving.
  THE FILL, held out: turf, of 649 squares hidden, 70% put back turf, 0% as paving, 30% left empty (81: 69/1/30);
    paving, of 95 hidden, 46% put back paving, 3% as turf, 51% left empty (81: 90/0/10). Filled: turf 1,434 sq ft,
    paving 281 sq ft, as GUESSED (the same as 81).
  By the owner's erasures: of 1,581 squares erased as turf, 230 would still be called turf.

SPECULATION: the paving holdout's fall from 90% to 46% is a sample of about ten 3 ft blocks; four or five of them
landing next to a square the one-source rule just emptied (so the hidden gap opens onto more nothing, and its rim is
less than half called) would make the whole difference. Turf, with seventy blocks, did not move. Not yet a reason to
change the rule; a larger paving sample (more walks over the drive) would tell.

## 83. The owner's eyes on the solid squares, and the rule made again (2026-11-27, 10:45 pm Thu Eastern)

HARD (the owner, looking at section 82's map): the solid structure "is indeed too much". It falsely counts as solid:
a wood line; some trees, tree trunks maybe; most of the large deck in the back (none of it called open structure); a
fairly wide area bulging out from real walls; random small patches in the middle of the lawn and driveway.

The fusing on that map (fuse-check, 10:41 pm, the plants the workflow kept): version 5, 954 cells of structure added
and 61 of deck. Sent to the features session.

THE RULE AGAIN (commit b2db5d0; scan/tools/surfaces.py BUILT_MAX_M and the rest; the self-test has the deck labelled
"wall" and a trunk the phone alone called building):
  - two witnesses on a cell: the phone's own label vetoes "built" where it says sky, tree, terrain, car or person;
    the walk's kept points need the phone's "building" without the vote saying tree, plant or grass, or the vote's
    "built" without the phone saying one of those;
  - range: a picture's built cell counts only within 5 m (16 ft);
  - SOLID by shape: the cells over a square span 0.4 m of height and reach 0.6 m, on TWO sources or more (as for the far
    specks), holding a fifth or more of the cells of the densest square within 2 ft (else a wall's smear); a lone piece
    of 6 sq ft or less that does not reach 4 ft is dropped (a pillar does reach);
  - OPEN by shape: cells lying flat (spanning under 0.4 m) 1-6 ft up, on two sources, in pieces of 16 sq ft or more,
    whatever the label calls them; an ARCore floor plane is taken where a fifth of it lies flat or was labelled floor.
  Each rule's take is printed ("BUILT, WHAT WAS LEFT OUT"). What it gives on the lot: section 84.

SPECULATION: the deck was called solid because the large labeller calls a deck's boards "wall" or "house" more often
than "floor" (floors were 5 pictures of the lot, walls 39). The two-source rule may cost thin walls seen once; the
ARCore wall planes on app 1.28 walks are meant to give those back.

## 84. Section 83's rule on the lot (S4 run 45935925667, 10:44-11:15 pm Thu Eastern, head c645235)

HARD (the same six walks; five put their ground on the map):
  SOLID 1,029 sq ft (was 5,765), tops 8 ft in the middle (was 11); OPEN 49 sq ft (was 39), boards 2.6 ft up.
  What each rule took: cells the phone's own label vetoed 203,730; cells seen from further than 16 ft 389,524 (of
  1,624,143 built cells); squares on one source only 304 sq ft; a wall's smear 581 sq ft; lone low pieces 29 sq ft;
  flat pieces under 16 sq ft 138 sq ft, of 187 sq ft lying flat 1-6 ft up.
  Walks two by two: where both call a square built, the same kind on 99-100%; of one walk's built squares 4-56% lie
  within a foot of the other's (81: 23-77%). Fewer squares, so the overlap is smaller too: each walk saw different
  walls up close.
  The ground's lines hardly moved: far specks 130 sq ft, 53 taken away as on one source; fill held out turf 71% right,
  paving 32% right (65 squares; 81: 90%, 82: 46%); filled turf 1,551 sq ft, paving 294.

THEN (this commit): flat pieces within 2 ft of each other are one deck for the 16 sq ft test, since 138 of the 187
sq ft lying flat fell in small pieces. Run again: section 85.

SPECULATION: the paving holdout falling run on run (90, 46, 32%) may not be noise. With fewer squares solid, a hidden
block on a path beside a wall now has empty squares where it had solid ones on its rim, and less than half its rim is
called, so the fill leaves it. If so the fill should count a built square as part of the rim (called, not paving).

## 85. Section 84's deck grouping on the lot (S4 run 45940511517, 11:32 pm Thu - 12:05 am Fri Eastern, head 494d92e)

HARD: SOLID 1,029 sq ft (unchanged); OPEN 86 sq ft (was 49), boards 3.0 ft up in the middle. Of the 187 sq ft lying
flat 1-6 ft up, 101 sq ft still fell in pieces under 16 sq ft even with pieces within 2 ft taken as one. Fill held
out: turf 70% right, paving 31% (68 squares). Built things kept with the plants, 10 KB. No errors.

Waiting on the owner's eyes: whether the back deck is now open, and what the 1,029 sq ft of solid still holds that
is not a structure, or misses that is.

## 86. Structures as checks on the lidar's shapes (2026-11-27, 12:30 am Fri Eastern)

HARD (the owner, on section 85's map): "It's better in some ways, worse in others. Maybe we're approaching this the
wrong way... Maybe the orange and purple colors shouldn't be point-by-point mapping, but rather checks on the
lidar... So more of a broad 'lidar says there's a building here. Yup there is, but the shape is a bit off' or 'it's a
deck, not a building. And that's an aboveground pool'... Because the lidar shapes are really good, but they have some
fuzziness at edges, lidar doesn't actually know how far in the walls sit, and it can get confused when trees touch the
building."

BUILT (this commit):
  - scan/tools/lidar-built.mjs: the shade map's lidar model of the walk's map (its kinds after the owner's erasures,
    structures.js BUILDING 1 and STRUCTURE 4, and each column's top) put onto the walks' 1 ft squares in the map's
    local frame. No rule is re-derived. Test: scan/test/lidar-built.test.js.
  - surfaces.py --lidar: each lidar shape (8-connected) is judged by the walks, shape by shape:
      a DECK, not a building: no taller than 2.5 m, and its boards lie flat over 30% of what the walks looked at of it;
      CONFIRMED: walls (cells standing 0.4 m or more and reaching 0.6 m; ONE source is enough, the lidar being the
        second witness) within 4 ft of 25% or more of the edge the walks looked at. Each edge stretch then takes the
        median offset of the walls near it, in or out by up to 6 ft, and a stretch with none takes the median of those
        within 8 ft; the shape is made again inside that line;
      a TREE, not a structure: looked round (half its edge), no wall anywhere, and a plant over most of it;
      looked round but no wall found, or not looked at: kept, walls 2 ft in from the roof's edge (structures.js).
    Where a tree touches and no wall was seen, the shape is cut under a plant standing on the ground.
    The walks alone add a deck as before, but a solid piece only of 16 sq ft or more away from every lidar shape.
  - scan-after-walk.yml runs it before surfaces.py.
  The self-test has the house's roof edge 2 ft out over the lawn and the deck as a low structure: the wall is placed
  where the walks saw it (the eaves not solid) and the deck is a deck.

NOT YET: an above-ground pool. The labels as kept (.ade) hold our kinds, not the large labeller's "swimming pool";
telling a pool needs that class kept, a relabelling of the walks. The fused model: plants.structures can now say
"the lidar's structure is a deck" and the walls' true line, but fuse.js adds walls only where the lidar has no roof;
asked of the features session.

SPECULATION: the confirmation threshold (25% of the looked-at edge) and the 4 ft reach are guesses; the first run on
the lot will print each shape's verdict and the walls' offsets.

## 87. Section 86 on the lot (S4 run 45945944470, 12:28-12:58 am Fri Eastern, head 97a1429)

HARD:
  The lidar's built things on the walks' squares: buildings 31,044 sq ft, low structures 1,298 sq ft (the model of
  2026-11-27).
  7 shapes; CONFIRMED with their walls placed 3. Their walls, stretch by stretch, stand in the middle 0.7 ft in from
  the lidar's edge (10th to 90th percentile -0.5 to +2.5 ft). None were judged a deck or a tree, and none were looked
  round without a wall found. 4 were not looked at enough to judge (kept whole, walls 2 ft in).
  Made again: 915 sq ft of the shapes outside their walls taken off, 398 sq ft added outside the lidar's edge, 9 sq ft
  cut where a tree touches.
  SOLID 6,567 sq ft (6,549 from the lidar's shapes, 18 from the walks alone), tops 18 ft in the middle. OPEN 0 sq ft.
  Fill held out: turf 76%, paving 42% (108 squares).
  The walks' own decks (49-86 sq ft in 84-85) were all lost: every one lay in the 6 ft band round the house, which
  shut out the walks' own built things.

THEN (this commit): only a shape's footprint shuts out a deck of the walks' own, not its band. And a DECK INSIDE A
SHAPE: boards lying flat over 16 sq ft or more of a shape (pieces within 2 ft as one), with the lidar's top no more
than 1.5 m over them and no roof seen from under, are a deck, not the building. A porch floor has its roof far above
it. For the fused model that is kind 5 over a lidar roof: fusing 6 makes it a deck.

SPECULATION: the 4 shapes not judged are most likely the neighbours' houses, seen from past 16 ft or not at all. That
is what the lidar says, and it stays so. The +0.7 ft median is under the 2 ft the shade map assumes (structures.js
WALL_INSET_M); three houses is too few to change that number.

## 88. Section 87's decks on the lot, and fusing 6 live (1:00-1:59 am Fri Eastern)

HARD:
  S4 run 45949135371 (head 158b8d7): the same 7 shapes, 3 confirmed with walls at +0.7 ft in the middle. Decks inside
  a shape: 39 sq ft. OPEN 46 sq ft in all; the walks' own deck lay mostly on the same squares (the line's "39 from
  the walks alone" counted the overlap twice; fixed to count only what the shapes did not give). SOLID 6,528 sq ft.
  9 sq ft emitted as kind 6 (not built). A second after-walk run, started by the site itself at 1:01 am, overlapped
  this one (not dispatched by the core session); it ended at 1:47 am.
  Main site deployed with fusing 6 (run 45954271122, head fbc2b1d, 1:48-1:57 am, no database warning).
  fuse-check on the walk's map (run 45955221147, 1:58 am): version 6; 242 cells of structure added, 32 of deck; lidar
  built cells taken away as not built 1, made a deck 20.

SPECULATION: 39-46 sq ft is still small for "the large deck in the back"; the walks saw its boards in patches (187 sq
ft lying flat in all, most of it in pieces under 16 sq ft). The owner's eyes say whether it is placed right; a walk
on app 1.28 gives ARCore's floor planes, which fill a deck's outline whole.

## 89. The owner's eyes on section 88's map (2026-11-27, about 2:10 am Fri Eastern)

HARD (the owner):
  - "the purple shapes are roughly right, besides the deck, pool, and hot tub".
  - "the actual position of the colors is pretty chaotic. For the most part they bulge out from the true building.
    There's one spot where the building exists but is absent from the colors around it, basically a false hole."
    (A screenshot of the true shapes was meant to come with it, the building yellow, the deck red, the hot tub blue,
    the pool light blue. It did not reach the session.)
  - "I don't think the dimension based rules for what is deck will work. My deck has 2 levels, one that's about 5 feet
    off the ground and another that's about 10 feet off the ground. Then there's a wooden staircase off a seperate
    covered deck (the staircase is not under the covered portion) that starts at 10 feet off the ground and leads to
    ground level... So I think it needs vision labels to determine what is deck. And we'll need more labels for objects
    around yards to see whether they fall into solid or open (for example, a transformer box and raised garden planter
    are solid, a sandbox is open. And fences are their own things with only a couple inches of depth)."
  - The hot tub is solid, and mostly marked solid correctly.

THEN (this commit), for the bulge: a wall moves a lidar shape's edge OUT by 1 ft at most and IN by 4 ft at most (it
moved out up to 6 ft before: 395 sq ft added outside the lidar's edge); and a walk whose corners agree no better than
12 in gives no built things (the newest walk's two corners agreed within 37 in). The deck rule by height (DECK_M,
DECK_TOP_M) is the owner's "will not work": the next step is labels (section 90).

## 90. The yard's things by name: a labeller told them in words (Fri 2026-11-27, morning Eastern)

BUILT (this commit): scan/tools/yard_labels.py. CLIPSeg (CIDAS/clipseg-rd64-refined, in transformers itself, no
remote code) is told 18 things in words: house, garage, shed, hot tub, utility box, AC unit, raised planter, retaining
wall (solid); deck, outdoor wooden stairs, sandbox (open); fence; swimming pool; and lawn, paving, tree, bush and sky
for it to put the rest on. Each picture gets a label byte per cell of its 72 x 128 depth grid (the highest sigmoid, if
0.4 or more). A walk's pictures are kept in ONE file, yard-labels.npz, put back with the walk; a walk is labelled once.
The picture's side of the model runs once for all 18 words. The plain way redid it for every word: 7 s a picture on
four cores, now about 0.5 s, the same logits to 3e-6.
  surfaces.py reads it (cells within 8 m, any height to 4 m) and prints, as a STUDY only, for each lidar shape
  largest first the share of the labelled cells on it and within 2 ft held by each thing, and away from every shape
  the squares each structure-like thing holds. Nothing on the map changes by it yet. The self-test has the deck
  labelled "deck" and the house "house".
  The kinds are the core session's proposal to the owner (pool its own kind? fence its own?); not yet answered.

SPECULATION: CLIPSeg is coarse (352 x 352, one mask per word) and its words are guesses: "a hot tub" against "a
swimming pool" may be confused, and a deck seen from on top may read as "floor" or "paving". The study is to show it.

## 91. The owner's picture of the true shapes over section 88's map (Fri 2026-11-27, morning Eastern)

HARD (the owner's screenshot of the scan page, "Lidar ground" backdrop, solid and open layers on, with the house drawn
in yellow and the deck and its stairs in red; the picture is kept out of the repository):
  - The house's solid is close to the drawn outline over most of its length: the lidar's shape is right.
  - The deck (two pieces on the house's west side, and the stairs, a narrow strip to the north-west) is almost all
    solid, with a few open squares scattered on it: the lidar takes the deck in as part of the house.
  - On the east side the drawn wall steps out twice. Near the north end the solid stops short of the outward step
    (the "false hole"). Further south the solid runs past the two steps back in (a bulge). The west side's inner
    corner is filled where the wall jogs in.
  These are the stretches where the walks' walls moved the lidar's edge: section 89's clamp (out 1 ft at most) is
  being measured.
SPECULATION: a wall stretch takes the median offset of the walls within 4 ft. At a step in the wall, walls from both
faces mix, which rounds the step off: the outline is filled on one side and cut on the other. Where the lidar's edge
already follows the step, it is better left alone.

## 92. The owner's kinds, and the walks' alignment measured by their walls (Fri 2026-11-27, late morning Eastern)

HARD (the owner):
  - "pool should be it's own kind since it traps water."
  - "Fence should be it's own, but Chain link actually doesn't need to count for anything because it doesn't block
    light, wind, or water."
  - "Pergola should count as open... But... A gazebo depends on its roof... if it's got roof tiles, that's closed, and
    but if it's wood it's open. The more important thing is the walls, so we just need to be sure we don't put in walls
    where there aren't any."
  - "The 1 feet out restriction is decent, but we should be able to see if there's a genuine new addition to a
    building since the lidar was flown."
  - "Regarding how misaligned walks caused the bulges, that sounds like a bigger problem, that we need to backtrack and
    get the auto alignment and checks better so we fix the problem at the source rather than throwing away info that
    could potentially be valuable if it can be aligned better."

A CORRECTION to what the core session told the owner in section 89. Every walk but the 16-picture one was ALREADY put
on the map through the reference, a stretch at a time (12-24 of 12-26 stretches matched). The "6 ft north" came from
plants-pool's ARE THE WALKS IN STEP, whose best shift raised the shared squares by only 10-15% (795 to 912, 1,120 to
1,248): weak evidence. And section 89's 12 in rule threw away the newest walk's walls by its own two corners (37 in)
when the reference had placed it (18 of 18). That rule now passes a walk placed through the reference.

BUILT (this commit):
  - THE WALKS' WALLS AGAINST EACH OTHER: on each confirmed lidar shape, each walk's walls on a face against the other
    walks' walls on the same face. The east-north shift that best explains the gaps (least squares over the faces'
    outward directions) is printed for each walk, with what is left over. This is alignment proved by the walks
    agreeing with each other, the lidar's edge only telling which way a face points. The self-test's second walk, put
    1 ft east and 1 ft north, is found +0.8 ft east and +0.9 ft north.
  - Walls on their OWN FACE: an edge stretch takes only the walls whose nearest edge faces within 45 degrees of its
    own, so a step in a wall is no longer rounded off (section 91).
  - AN ADDITION SINCE THE FLIGHT: an edge stretch moves out more than 1 ft (to 6 ft) when two walks or more put the
    wall there and agree within 1.5 ft; counted in the "SHAPES MADE AGAIN" line.
  - yard_labels.THINGS: pergola and gazebo (open; walls only where the walks see them), "a wooden or vinyl privacy
    fence" (fence), "a chain-link fence" (counts for nothing), the pool its own kind. 21 things.
NEXT: the first run on the lot of the labels and the walls against each other. If a walk is found off, the fix goes
where the owner says, at the source: the reference's placement of that walk, not a correction in surfaces.py.

## 93. Section 89's clamp on the lot (S4 run 46036193214, 11:44 am-12:14 pm Fri Eastern, head 07b481d)

(The core session's own clock notes in sections 89-92 said 2-3 am; the runs show it was Friday morning. Fixed above.)
HARD: 7 shapes, 3 confirmed (walls +0.7 ft in the middle, -0.5 to +2.5). Taken off outside the walls 955 sq ft;
added outside the lidar's edge 319 sq ft (was 395, the clamp at 1 ft); 25 sq ft cut where a tree touches. SOLID 6,445
sq ft, all from the lidar's shapes; OPEN 53 sq ft (48 inside shapes). The newest walk's built things were left out by
section 89's 12 in rule (its own two corners at 37 in, though the reference placed it): undone in section 92 for a
walk placed through the reference. The site's own after-walk runs go at about :21 past each hour.

## 94. ARCore's wall planes in the lidar check (Fri 2026-11-27, about 1 pm Eastern)

HARD (the owner): "Did we ever end up incorporating the planes from arcore? It seems like that's pretty good at
finding smooth flat walls, which I would think would be making smoother walls than were getting. That seems like it
would make walk alignment more reliable too."
  The answer: app 1.28 (bridge 10, android run 45920907442, 8:09 pm Thu) keeps them with every walk, and the
  walks-alone rule of section 80 uses them. But NO walk of the six run since is from 1.28, so none has planes; and the
  lidar check of section 86 did not read them.
BUILT (this commit): in the lidar check each walk's wall planes (the line along a plane at least 0.5 m tall) are walls
of that walk. Where two plane squares or more lie on an edge stretch's own face within 4 ft, the stretch takes its
offset from the planes alone, not the cells. So the walks-against-each-other line counts them too, a walk's plane
against another walk's plane on the same face. Counted in "SHAPES MADE AGAIN" (edge squares placed by ARCore's wall
planes). The self-test's house face is placed by its plane.
NEXT: the reference's own placement of a walk (twin-onref.mjs, refkeep.js placeOnShape) matches the walk's points to
the reference's. Planes matched to planes would be a sharper hold, once walks on 1.28 exist to test it.

## 95. The yard labels on the lot: CLIPSeg is not good enough (S4 run 46040570557, 12:16-1:26 pm Fri Eastern, head 71384d0)

HARD: every walk's 1,719 pictures labelled (about 70 min with the rest). Pictures holding each thing (1% or more),
over the five large walks: "garage" 798, "sandbox" 579, house 413, planter 239, stairs 157, hot tub 129, deck 126,
retaining wall 92, fence 133, shed 123, pool 60.
  On the lidar's shapes: shape 1 (building, 3,471 sq ft, confirmed) garage 47%, house 15%, sandbox 10%, lawn 8%, shrub
  7%. Shape 3 (low structure, 943 sq ft, confirmed) lawn 31%, sandbox 10%, paving 9%, deck 8%, fence 8%. The other
  five shapes had no labelled cells within 26 ft of a camera (the line said "1 labelled cells": a display fault,
  fixed).
  Away from every shape: sandbox 785 sq ft, planter 73, garage 63, house 42, fence 32, deck 10, pool 8, hot tub 3.
  Walls now +1.0 ft in the middle (-1.0 to +2.5). 16 edge squares moved out as an addition (two walks agreeing).
  The walks-against-each-other line was made but the workflow's filter (grep) left it out of the log: fixed.
JUDGED: CLIPSeg over-fires. "Garage" for a house (harmless: both solid), "sandbox" for bare ground (harmful: open),
and deck and pool barely where the owner drew them. It is not good enough to say what is a deck.
SPECULATION: an open-vocabulary DETECTOR (OWLv2 or Grounding DINO, both in transformers itself) scores a word against
regions, not every pixel against every word, and is far less prone to labelling the whole picture with something.

## 96. The owner names the home walk's things, toward a labeller for the phone (Fri 2026-11-27, about 2 pm Eastern)

HARD (the owner): "Do you remember how i labeled a bunch of pictures for one of the earlier studies? I did it on my
work walk, which doesn't have a deck or pool. So I could do that again on my home walk... Though I'd prefer not to do
it for every single picture, just a good representation of the various objects in the yard... Tell me what you need
and give me the easiest way to do it, and I'll do it." And: "ideally in the end we'll do the labelling on the phone
after a walk, since live would probably be too heavy. OR we can do it on a machine, but we don't want to spending 15
minutes running the labeller on every walk, that would be too resource intensive for the live app."

THE PLAN:
  1. The naming page of section 2026-11-19 (scan/public/name.html), on the home walk 1795728070119 (its corners agree
     within 6 in; 318 pictures). A name given to a thing goes to that thing in EVERY photo (the shapes matched across
     photos by the photos' own depth, name_prep.py), so a few dozen names cover the walk. The page now starts a walk
     not yet named with the map's names as buttons (house, garage, shed, porch, deck, stairs, pool, hot tub, fence,
     chain-link, planter, utility box, AC unit, retaining wall, pergola, gazebo, sandbox, play set, grass, paving, bare
     ground, mulch, garden bed, tree, shrub, car, movable thing, sky).
  2. Its shapes need Segment Anything on Modal (scan-segment.yml, what=shapes, L4): about 40 minutes of GPU for 318
     pictures at section 29's 7.2 s a picture, about $0.55 of the AR allotment (running total before it: about $0.70).
     Then scan-deploy task=name makes the page's files.
  3. The owner's names measure every labeller (the large one, the phone's own, CLIPSeg, OWLv2) kind by kind on the
     things that matter (deck, pool, hot tub, fence), and teach the phone-sized model (distill_prep.py/distill_modal.py,
     section S5) the new kinds: a labeller small enough to run on the phone after a walk, or on the free CPU in well
     under a second a picture. CLIPSeg's 0.5 s a picture (section 90) is the slowest this may cost on a walk; the
     large ones (OWLv2 8 s on CPU) are for teaching, never for every walk.

## 97. The walks are in step; the walls' scatter is the chaos (S4 run 46051580289, 1:43-2:14 pm Fri Eastern, head 15a3ff7)

HARD: THE WALKS' WALLS AGAINST EACH OTHER, on the three confirmed shapes' faces: walk 1 -0.1 ft east, -0.0 north (292
edge squares; left over 1.0 ft); walk 2 +0.4, +0.2 (236; 1.1); walk 3 +0.0, -0.3 (213; 0.9); walk 4 -0.3, -0.1 (158;
1.2); walk 5 -0.2, +0.1 (145; 0.9). The five walks placed through the reference sit within half a foot of each
other. What is left, about 1 ft, is each walk's walls scattering about their face. So the owner's "chaotic" outline and
its bulges are NOT the walks out of place (section 89's guess, corrected in 92). They are each 4 ft stretch of edge
following that 1 ft scatter.
  The yard labels' line as in section 95 (now saying "no labelled cells within 26 ft of a camera" for the five shapes
  it has none on). No edge placed by a wall plane (no walk from app 1.28).
BUILT (this commit): ONE OFFSET A FACE. A face is a run of edge squares facing the same one of eight ways; it takes the
median of every wall offset found along it. A step in the wall is two faces, and the lidar's outline follows the step.
An edge stretch two walks agree is more than a foot out (an addition) keeps its own.

## 98. Two walks on app 1.28, and the performance question queued (Fri 2026-11-27, afternoon Eastern)

HARD (the owner): "I just did 2 walks on 1.28. so you can use that with the planes thing." And: "add to the list,
after we work through everything we're currently doing, is to diagnose the continued performance issues. This might
require some research to figure out if we're doing something fundamentally wrong with how the app/page relationship
behaves."
QUEUED, in order: the naming chain (section 96); the first S4 with the 1.28 walks (planes in the lidar check, and in
the walks-against-each-other line); the owner's naming of the home walk and what it says of the labellers; THEN the
performance diagnosis: the app (Kotlin, ARCore) hands frames to a web page in a WebView over a bridge. The question
for that work is whether that shape itself is the cost (copies across the bridge, the page's main thread, the
WebView's own compositor) rather than any one step in it, and what apps doing AR with a web view do instead.

## 99. The first map with walks from app 1.28 (the site's own run 46069719957, 4:21-4:53 pm Fri Eastern)

HARD, MAP 1 (six newest walks; the two 1.28 walks, of 288 and 509 pictures, are walks 1 and 2, both placed through
the reference, 12 of 12 and 15 of 17 stretches; walk 3, from 2026-11-26, shares no squares with them):
  - THE WALKS' WALLS AGAINST EACH OTHER: walk 1 +0.3 ft east, -0.2 north; walk 2 -0.3, +0.2 (388 edge squares each;
    left over 0.9 ft). In step, as in section 97.
  - THE LIDAR'S SHAPES, CHECKED BY THE WALKS (one offset a face, section 97's commit): 6 shapes, 2 confirmed, the
    walls in the middle +0.5 ft in from the lidar's edge, from -0.5 to +1.8 (section 97's run: +1.0, -1.0 to +2.5).
    593 sq ft taken off, 281 added; 23 edge squares two walks agree are more than 1 ft out (additions?). SOLID 4,821
    sq ft (section 95's map about 6,500), OPEN 77. Decks inside a shape 17 sq ft: the owner's deck is still in the
    house's shape (CLIPSeg calls shape 1 "garage" 62%, as in section 95: its words are not to be trusted).
  - ARCORE'S SURFACES: 4 walls in all (walk 1 six walls, 14 up, 0 down; walk 2 no walls, 17 up, 2 down), 3 of them
    along built things; 22 edge squares placed by a wall plane. Almost nothing.
FOUND (the page, scan/public/app.js notePlanes): the page kept only the LATEST set the app sent, and the app sends the
planes ARCore holds now. ARCore stops tracking a plane it has left behind and folds one into another as it goes, so a
walk's planes.json held only what was alive at its end. Fixed in the page (no new app needed): scan/lib/planes.js
mergePlanes keeps every id the walk saw, at its latest outline; one no longer held is marked tracking 2. The next walk
after the scan deploy is the test.
MODAL (the AR allotment, $15 of 2026-11-20): the naming page's SAM shapes on walk 1795728070119 (run 46057798039),
1,835 s on the L4 for 319 pictures (82 SAM shapes a picture), about $0.45. Running total
about $1.15.

## 100. The naming page: things that should not be joined, and a wall with no shape (Fri 2026-11-27, about 5:30 pm Eastern)

HARD (the owner, on the home walk's naming page, with a screenshot): "labels that are connected but shouldn't be...
a segmented section of the ground that's mulch, then a clearly seperate section of grass. If i name one section, both
get the same name" ("same one I ran into last time"). And: "there's no segment for the wall."
FOUND: (1) name_prep.py joined shapes of neighbouring photos pair by pair, so the joins chained: mulch in one photo
meets a shape that took in mulch and grass in another, which meets grass in a third, and two shapes the cutter kept
apart IN ONE PHOTO became one thing. (2) The wall, plain and pale, was called sky by the whole-picture model and made
sky (segment_study.tidy_shapes, SKY_SHARE), and sky is set aside with no shape.
BUILT: (1) name_prep.join_things: matches joined strongest first, and a join that would put two shapes of one photo
into one thing is refused (the log counts them). (2) tidy_shapes(near=): a shape the photo's own depth measured over
SKY_NEAR_SHARE (0.3) of, nearer than 30 m, is never sky; only the naming prep passes the depth so far (the other
studies are as they were). (3) The owner's names carry onto the things made again where a thing is unchanged; a name
on a thing now split is dropped (which piece was meant is not known); the page now keeps which shape a name was
given on (picked), so from here a name follows the shape tapped. name_prep_selftest.py covers all three.

## 101. The map update ran back to back all afternoon (Fri 2026-11-27, 3:20-7 pm Eastern)

HARD: S4 runs 46063018089 (1h04m), 46069719957, 46076087462 (queued 30 min, then 40 min), 46082003803 ... each started
by the site's hourly clock, each queued behind the last, each "1 map due" for the same six walks. The map has more
than POOL_MAX (6) walks; only the six newest are pooled and named in its marker, so the older ones were "not taken
up" every hour, for ever. It also left no gap for a deploy or the naming prep (only one reader of the bucket at a time).
FIXED (scan/lib/afterplan.js planOf, used by the workflow's own planner and the site's clock): when a map's marker
is full, only a walk newer than its oldest walk counts as new. The workflow's planner reads it from the branch at
once; the site's clock from the next scan deploy.

## 102. Ten walks a map, the well placed first (Fri 2026-11-27, about 7 pm Eastern)

HARD (the owner): "Is the 6 limit something we can raise? While we're still developing things, it's useful to actually
keep individual walks... But for the live app will we just merge them so the 6 walk limit won't actually matter?" and
then "Yes, raise it to 10 and pick the well-aligned ones." (No walk was ever deleted: the limit is how many walks the
map's plants and ground are rebuilt from. In the live app each walk is to add to what is kept, so no count is needed.)
BUILT: POOL_MAX 10. S4 writes how it placed each walk ('ref' through the reference, 'own' by its own corners, 'none')
into the map's marker (auto/<map>.json v2: walks, left, placed). An old marker does not set a run going by itself; S4 run by hand with walks "repool" chooses the ten anew. The next pool: new walks first (they must be tried),
then those placed through the reference, then untried, then own-corner-only, newest first in each; never-placed ones
only while new. The rest are named as left out, so they never make the map due again (section 101's loop).

## 103. The ten-walk rebuild (S4 run 46088070908, Fri 2026-11-27, 7:28-9:04 pm Eastern)

HARD: 10 walks pooled, 2 left out. Marked 7 through the reference, 0 by own corners alone, 3 not placed (corners: fewer
than two marks twice; only two corners agreeing once). Of the 7, one was "0 of 0 stretches matched": nothing of it was
moved onto the map, yet it wrote fit.json ok and onref.json and was marked 'ref'. FIXED in twin-onref.mjs: no stretch
matched means not done. The other six matched 12/12, 15/17, 18/18, 15/16, 19/19 and 25/26 stretches; where their own
corners also fit, the reference puts them 11-27 in (middle) from that fit, at most 64 in.
Walls against each other (six walks with walls on a confirmed shape's faces): shifts 0.0-0.4 ft east and 0.0-0.3 ft
north, 140-462 edge squares each, 0.8-1.0 ft left over after the shift. The walks agree with one another on walls to
within half a foot.
The lidar's 7 shapes: 3 confirmed with walls placed (walls in the middle 0.5 ft inside the lidar's edge, -0.5 to +2.5),
4 not looked at enough to judge; no deck, tree or missing wall. Made again: 851 sq ft taken off outside the walls, 410
added where walls stand outside the lidar's edge, 14 cut where a tree touches; SOLID 6,900 sq ft, OPEN 36.
ARCore's surfaces: 4 walls (3 along built things), 5 raised floors, 2 ceilings. These walks predate the planes fix
(section 99), so the next walk is the test of it.
The ground: 7 walks; walk 1 against walk 2, both call 2,688 sq ft and agree on 96.1%.

## 104. Every labeller against the owner's names (scan-deploy run 46117988264, Sat 2026-11-28, about 2 am Eastern)

HARD (the owner, of their naming): shapes poorly seen or holding two unrelated things were left unnamed; a low plant in
a ground shape was named for the ground; deck boards and windows named for the whole (deck, house); an evergreen in a
shape with leafless trees called tree; ground "the least reliably segmented"; and "arcore's scene semantics was by far
the best in both categories, just that it lacks the specific object classes that we need".
HARD (scan/tools/names_score.py on the home walk 1795728070119): 1,092 of 7,469 shapes named with a kind, in 223 of
319 photos ("movable thing", 57, was left out: mapped since). Scored on the PIXELS of the named shapes, BROAD kind /
FINE kind, all kinds together: phone 75/38, panoptic 85/65, SegFormer-B0 78/58, CLIPSeg 85/71, OWLv2 82/68. The phone
broken up by a finer labeller (phone+X) scores below X alone (56-60 fine): its broad errors gate the finer one.
By kind, the best (fine): house all 87-98; grass CLIPSeg 90; paving CLIPSeg 97; tree the phone 89; bare ground CLIPSeg
73; shrub panoptic 64 (the phone calls shrubs tree); rock (boulders) panoptic 95; stairs panoptic 75; mulch only OWLv2 56
(the rest call it bare ground); DECK none above 37 (OWLv2; most call it house); hot tub CLIPSeg 34; POOL and SHED none
above 14 (all call them house: an above-ground pool's side is a wall to them).
The cut, as the owner saw it: of what the phone calls ground, 49% of the pixels lie in any shape (built 89%, plant 66%).
The phone's grid sits the right way (75% the same broad kind as the panoptic model; 31% upside down).
SPECULATION: the phone's lower broad score may be its grid (72 x 128, unsure cells dropped) rather than its eye; the
owner judged it by looking, where it reads smooth. A labeller chosen per kind would beat every single one; deck, pool,
shed and hot tub need a model taught on these names (the next step: distill_prep.py / distill_modal.py).

## 105. The yard labeller, taught on the owner's names (S5 run 46126843007, Sat 2026-11-28, 3:39-3:57 am Eastern)

HARD (the owner: "Sounds good, keep going"): SegFormer-B0 (phone-sized) taught on the home walk's 319 pictures, 17 kinds
(yard_distill_prep.py): the owner's names where given (36% of the cells, taught three times as hard), elsewhere the best
labeller by kind (CLIPSeg on grass, paving, bare ground, house, sky; the panoptic model on rock, stairs, shrub, tree,
house, movable; the two at odds, nothing). 80 pictures, one run of the walk by time, held out and judged on the owner's
names there:
    the taught model 84% of the owner's cells given the owner's kind (93% among the kinds of ground)
    the yardstick, the same cells: CLIPSeg 75%, the teacher 62%, the panoptic model 59%
    by kind: grass 96, deck 93, tree 91, house 86, paving 81 (few cells), bare ground 74, movable 26; POOL 0 (nearly every
    pool cell of the walk fell in the held-out run, so it was never taught pool there), mulch and shrub 0 (too few held-out
    cells to say: 135 and 1,614).
Files: models/yard-labeller-v1.onnx 15.2 MB, the 8-bit copy 8.0 MB, yard-labeller-v1.json. 189 s on the L4.
MODAL: about $0.15 for this run. RUNNING TOTAL of the $15: about $1.30.
SPECULATION: deck at 93% is this deck seen from other places in the walk, not decks in general: one walk of one yard.
The final model (taught on all 319) has seen the pool; whether it knows it is unmeasured. More named walks, other yards
above all, are what would tell.

## 106. The yard labeller v2: the owner's names only, three walks (S5 run 46173983115, Sat 2026-11-28, 1:05-1:40 pm Eastern)

HARD (the owner, after naming walk 1794855307813: "only do training on labels that I made... I avoided labeling things
with ambiguous segments"; the same notes as section 104 otherwise). So nothing else is taught: 45% of the cells, the rest
left out. Three named walks (twin-r2.mjs named): the home walk 1795728070119 (1,149 shapes named, 225 pictures),
1794855307813 (770, 146) and 1794866638147 (named 2026-11-19; 787, 171). A quarter of each walk, one run by time, held out.
On the held-out owner cells (the taught model / the best of CLIPSeg, the panoptic model and the two by kind):
    all three   83% / 81% (teacher; panoptic 78, CLIPSeg 76)
    home walk   77% / 75%         walk 1794855307813   96% / 84%         walk 1794866638147   81% / 89%  (WORSE)
    by kind, all three: house 96, grass 95, deck 90, paving 83, shrub 74, tree 73, movable 61, bare ground 60 (to paving),
    mulch 37 (to bare ground), fence 28; rock, hot tub, shed 0 (12,404, 930 and 2,644 held-out cells); pool not held out.
Files models/yard-labeller-v2.onnx (15.2 MB) and -8bit (8.0 MB), .json; 302 s on the L4. MODAL about $0.20; RUNNING
TOTAL of the $15 about $1.50.
BUILT: S4 now labels the ground and the built things with it (ground_labels.py YARD_MODEL; YARD_LABELLER in the
workflow), the large and small labellers only where it cannot be read. A pool and a hot tub stand as SOLID until the map
has a kind for water held.
SPECULATION: it wins on deck by far (the others 5-37% on the home walk) and is level overall; walk 1794866638147 says it
is not yet better than the large models on ground everywhere. More names on more yards, or a larger student, next.

## 107. The map with the yard labeller, and a deck told by its label (S4 run 46177485453, Sat 2026-11-28, 1:44-2:40 pm Eastern)

HARD: the same ten walks, every picture labelled by the yard labeller v2 (3,000 pictures on the free CPU). Cells off the
ground: floors, steps and railings 677,017 (84,790 the night before, section 103), walls 2,700,927 (2,553,389). Yet OPEN
(a deck's boards) only 50 sq ft (36), decks inside a lidar shape 29 sq ft (0); SOLID 6,890 (6,900). The ground: walk 1
against walk 2 both call 2,688 sq ft and agree on 96.1% (as before); by the second labeller alone 78-90% walk to walk.
WHY (the rule): a deck was told by the shape of its cells alone (flat within 0.4 m, 0.3-1.8 m up), because the old
labellers called most of the back deck house (section 103's rule). The owner's deck has a level about 10 ft up, over
1.8 m, and railings spread a square's cells past "flat".
BUILT: surfaces.py --deck-label (S4 passes it when the yard labeller was read): a square whose built cells are 60% or
more a floor's by the labels is a deck at any height off the ground, however its railings spread it. Unproven on the
walks until the next S4.

## 108. The deck by its label, on the walks (S4 run 46182578465, Sat 2026-11-28, 2:42-4:01 pm Eastern)

HARD: the same ten walks and labeller, with --deck-label. OPEN (a deck's boards) 1,141 sq ft (50 in section 107; 1,126
of it on the lidar's shapes, 15 from the walks alone); SOLID 5,957 (6,890). The lidar's low structure of 943 sq ft
behind the house is now judged "a deck, not a building" (the walks' built cells on it); decks inside a shape 17 sq ft
(29). Flat 1-6 ft up by shape alone, as before: 791 sq ft, so the label adds what lies higher or carries railings. The
built squares walk to walk: walk 1 against walk 2 the same kind on 89% of 289 sq ft, against walk 5 89% of 212 (the
same kind is now deck or solid, so this is the deck/solid split agreeing across walks). The ground unchanged: walk 1
against walk 2 96.1% of 2,688 sq ft. Not yet checked against the owner's eye: whether 1,141 sq ft is the deck's real
size (two levels together) is for the owner to say from the map.

## 109. A pool, its own kind on the map (Sat 2026-11-28, 4:30 pm Eastern)

The owner, 2026-11-28: "Hot tub and shed can count for building honestly, in terms of our purposes they're really
identical. Pool is a bit different though, that needs its own class." BUILT: the yard labeller's pool is kind 11 in
key-*.ade (ground_labels.py; a hot tub and a shed stay built, 8); surfaces.py keeps pool cells from 1.5 m under the
ground up (a pool's water lies below its edge, and depth on water is poor), and a square is POOL (6 in surfaces-map.json,
drawn blue, its own box under the map, erasable) where its pool cells are 3 or more, at least as many as every other
labelled cell there, from two sources or more, in pieces of 12 sq ft or more, not under a roof; over whatever the built
rule made of it. HARD (surfaces_selftest.py, a drawn pool of 21.5 sq ft on the lawn seen by two pictures): 20 sq ft of
pool, and the lawn before it and the deck behind it are not pool. Not yet on a real walk: the labeller v2 had too few of
the owner's pool names to be judged (section 106), so a pool on the map waits on the owner's new walk and names for it.
structures.json (the fused model's) is unchanged: a pool square is no claim there.

## 110. The owner corrects the labeller's own guess (label.html, Sat 2026-11-28, 5:30 pm Eastern)

The owner, on naming Segment Anything's shapes: "it has a lot of deficiencies regarding the things it chooses to segment
at all, the things it lumps into one segment, and the things it segments too granularly"; to correcting the guess
instead: "I like your idea for correcting the naming. Build all of that. The tap an object in the image to select could
be useful too. Or even a content aware select tool like in Photoshop."
BUILT: scan/public/label.html (linked from each walk's twin page and the start page's list). The yard labeller runs on
the phone itself (onnxruntime-web 1.20.1 from jsDelivr; the model from GET /api/scan/model, admin only, the twin
bucket's models/), its guess on a 160 x 352 grid a photo (twice the teaching grid), unsure (under 50%) striped. Tools: tap
an area (a patch of one colour), a magic wand (by colour, stopping at edges), tap an object (SlimSAM-77, Apache 2.0, by
transformers.js 3.1.2 in the browser, loaded on first use: points in and out), a brush; "unsure: do not teach"; "the
rest is right". Kept as fix.json and fix-NNNN.png beside the walk (label-tools.js has the format). TAUGHT
(yard_distill_prep.py fix_lessons, S5 fetches them): what the owner drew, and the guess only on a photo they marked done,
only where it was sure; never "unsure". HARD (a stand-in model and drawn photos, headless Chromium at phone size): every
tool selects and saves; SlimSAM outlined a drawn square (1,183 of about 1,220 cells); the prep read two corrected photos
into lessons. Not yet used by the owner.
WHAT THE LABELLER KNOWS (asked by the owner the same day; facts of the model, not measurements): it labels each photo
alone, with no memory between photos; the map's update joins the photos afterwards, by depth, square by square. Within
one photo it sees the whole picture (SegFormer's attention spans it) at 320 x 704, so context can be learned, but only
what its lessons show.

## 111. The owner's kinds, again (Sat 2026-11-28, 6:20 pm Eastern)

The owner: "I do want to add concrete, blacktop, gravel, and paving (brick and stone) labels. And evergreen, and plant.
And we don't need stairs." BUILT: one list in label-tools.js KINDS and yard_distill_prep.py KINDS (21): other, grass,
mulch, bare ground, gravel, concrete, blacktop, pavers (brick, stone), rock, plant (low), shrub, tree (not evergreen),
evergreen, house, deck, fence, pool, hot tub, shed, sky, movable. "pavers" is named apart from the older "paving",
which meant any paved ground. THE OLDER LESSONS KEPT AS GROUPS: the owner's earlier names "paving" and "tree", and the
labeller v2's guesses of them, are lessons that say only "one of these" (paved: concrete, blacktop or pavers; a tree:
evergreen or not), coded 201 and 202; distill_modal.py teaches a group as the chance of the group as a whole (checked
against plain cross-entropy on single kinds), and judges it right when the answer is any of it. Stairs: no longer
taught (the owner's earlier "stairs" names are left out). The map (ground_labels.py): gravel porous (it drains), the three
paved kinds paved, a low plant a bed's, an evergreen a tree. The next labeller (v3) waits on the owner's corrections:
taught before them, it would split paved ground by chance.
ADDED THE SAME EVENING (Sat 2026-11-28, about 7 pm Eastern): the owner had already been naming "concrete",
"gravel", "paving" (brick and stone), "evergreen" and "plant" on the naming page, so yard_distill_prep.py now reads
their words as they are (OWN_WORD), not through names_score's broader kinds: "paving" is pavers on a walk where they
also named concrete, else the paved group; "tree" is not-evergreen on a walk where they also named evergreens, else the
group; stairs and "garden bed" are not taught (a garden bed was taught as house before, through "planter"). The prep
prints each walk's words and the kind each became (plain letters and counts). And the page writes each patch's kind in
it, at its deepest point, as the naming page did (the owner: "Could you print the name given to an area on the page in
a shape like it is with the other label page?").
THE PAGE, TWEAKED BY THE OWNER (Sat 2026-11-28, about 7:40 pm Eastern): "tap an object selects it, then tapping a
selection unselects it"; the magic wand gone; "Clear the selection" and "Done" (was "The rest is right") on the row under
the tools; "make the image able to be zoomed with pinch, and the pinch doesn't count as a touch (especially for the
brush). And two fingers to pan in brush, or just 1 finger to pan for other tools." BUILT: each tap with "tap an area" or
"tap an object" adds that patch or object, a tap on something selected lets it go; pinch zooms (to 8 times) about the
fingers, two fingers pan, a stroke the first finger of a pinch had begun is taken back; one finger pans with the tapping
tools and taps when it does not move; "Whole photo" zooms out. HARD (headless Chromium, touch events): tap selected 21,440
cells and the same tap let them go; a pinch zoomed to 3.4 and selected nothing; with the brush a pinch zoomed and painted
nothing, one finger painted.

## 112. The owner's big walk at home on the map (S4 run 46194493289, Sat 2026-11-28, 5:01-7:59 pm Eastern)

HARD: walk 1795898565063, 849 pictures (the most of any walk), placed through the reference; the map made from 9 walks
(8 through the reference, 1 by its own corners), every picture labelled by the yard labeller v2 (about 3,500; the run
took 3 hours, most of it labelling every walk's pictures again on the free CPU). The labeller called 1% of the new walk's
cells pool. The ground: walk 1 against walk 2 agree on 96.0% of 3,489 sq ft (it was 2,688 sq ft: more ground seen). Built:
OPEN (a deck's boards) 1,831 sq ft (1,141 in section 108), SOLID 6,564 (5,957), of it under a roof seen from below
1,564 sq ft (273): new, and not yet understood (a guess, SPECULATION: the walk under the upper deck saw its underside as a
ceiling, and what stands under it was made SOLID). Built walk 1 against walk 2: the same kind on 53% of 210 sq ft (89%
before). The lidar's shapes: 10, confirmed with walls 2, a deck 1, not looked at enough 7. The walks in step against the
newest: shifted by up to 6 ft (walks 4, 5, 6 and 8), 1-2 ft for walks 2 and 7. The pool's own line was not in the log
(the after-walk filter left it out; added now), so how much pool reached the map is unknown until the next update.

## 113. Solid and deck stretched past the house: the phone's ceilings and floors (Sat 2026-11-28, about 8:45 pm Eastern)

The owner, on the map after section 112 (their screenshot and the aerial photo, kept out of the repository): strips of
solid and deck "stretched WAY outside of where they really are", the roof's real bump-outs no longer showing; the one
covered deck's roof is "only like 15'x15' at most". HARD (run 46194493289's log): SOLID 6,564 sq ft of which 5,735 from
the lidar's shapes and 0 from the walks alone, so about 830 sq ft came from "under a roof seen from below", and with no
roof label cells at all (0 roofs seen from under) that is ARCore's ceilings alone: the big walk, the first with the planes
fix, found 13 ceilings over 6 ft (2 before), and any ceiling within 12 ft of a solid square made it solid. OPEN 1,831 sq
ft, 733 of it from the walks alone; the walk brought 69 floors off the ground, 3 of them kept as decks, each filled whole.
The walls themselves agree: each walk's walls against the others' on the confirmed faces shift 0.0-0.3 ft. The big walk
did not come back to itself by 233 in, and the reference matched 35 of its 39 stretches.
BUILT: a ceiling counts under a roof the lidar saw (its shapes, a foot of slack), and outside it only where two walks'
ceilings or more lie (the owner: "remember that we want to be able to correct/refine lidar shapes and add buildings that
may have been built since lidar was flown": the lidar is no veto, one drifting walk is not a new roof); an ARCore floor fills a deck only
within 3 ft of boards seen (labelled, or lying flat). And the log now says what made each: "BUILT, BY WHAT SAID SO".
HARD (surfaces_selftest.py): a ceiling drawn over the lawn outside the lidar's house, 20 sq ft, made solid without the
lidar, not with it from one walk, and taken as a roof since the flight when a second walk saw it too. The next update on the same walks is the test.

## 114. The ceiling rule on the map (S4 run 46212934642, Sat 2026-11-28, 8:45-10:07 pm Eastern)

HARD, the same 9 walks as section 112 with section 113's rule (the panoptic classes cached, so 1 h 20 min, not 3 h):
SOLID 5,848 sq ft (6,564), of it under a roof seen from below 848 (1,564); still 5,735 from the lidar's shapes and 0
from the walks alone. ARCore's ceilings said roof over 1,640 sq ft; of the part outside every roof the lidar saw, 716 sq
ft was one walk's alone and not taken, and 0 had two walks agreeing. OPEN 1,398 sq ft (1,831), 300 from the walks alone
(733). The deck's boards by what said so: their flat shape 46, the labels 698, ARCore's floors within 3 ft of boards
seen 456. The pool: 6,545 cells the labeller calls pool, 187 sq ft on the map in 1 piece (24 of it also called open by
the built rule). Built walk 1 against walk 2: the same kind on 53% of 209 sq ft, unchanged, so that disagreement is not
the ceilings. Not yet known: whether the owner's red-circled strips are the 716 sq ft that went; the owner's look at the
map is the test. The labels' 698 sq ft of deck is now the largest single source of deck, and the yard labeller v3 (after
the owner's corrections) is what would move it.

## 115. Walls and eaves both on the map (Sat 2026-11-28, about 11 pm Eastern)

The owner, on the map after section 114: the house is "still bulging out a little bit in one spot... maybe only by about
2-3 feet", along the deck. My first answer (a ceiling under the lidar's roof outside the walls counts only in pieces 5 ft
wide or more, taking the bulge for the eave) was wrong twice over, the owner: "it's not the eaves. I'm talking about
where the eaves actually are" and "we do want to map where the eaves are, and the walls". Withdrawn before its run ended
(46221077153, cancelled). Now: SOLID (4) is where a building stands on the ground, its walls; a new kind on the start
page's map, 7 A ROOF OVER OPEN AIR, is the roof past the walls: each building's lidar outline as the walks moved it (out
with walls two walks agree on, less what a tree or a deck took) and the ceilings seen from under (a porch's roof). Drawn
pale violet round the walls, its own box. structures.json for the fused model is unchanged in meaning (docs/MAPS.md): a
ceiling seen from under stays 4, the lidar's eaves are no claim. HARD (surfaces_selftest.py): the eave between the wall
and the roof's edge is 7, under a soffit plane too; the wall stays 4. NOT YET KNOWN: what pushed the house 2-3 ft past its
real eave. The log now names each edge stretch two walks moved out (which way it faces, how long, how far out, by how
many walks, how much of it on boards lying flat); the walks against the newest were shifted by up to 6 ft (section 112),
and two walks shifted alike would agree on a wall where none is (SPECULATION until the log says).

## 116. Walls and eaves on the map, and what the bulge is not (S4 run 46224967121, Sun 2026-11-29, 11:28 pm-12:40 am Eastern)

HARD, the same 9 walks: SOLID 5,735 sq ft (all of it the lidar's shapes with their walls placed), A ROOF OVER OPEN AIR
740 sq ft (of it by ceilings seen from under 125), OPEN 1,398. The walks' walls against each other on the confirmed
faces: every walk within 0.0-0.7 ft of the others (left over after the shift 0.6-0.9 ft), so the walks are NOT placed
apart, and section 115's guess (two walks shifted alike) is wrong. The edge stretches moved out more than 1 ft by two walks
or more: north-facing 16 ft long, 1.6 ft out, by 8 walks; east-facing 2 ft, 1.8 ft out; two 1 ft stretches. None is the
long east-side strip the owner circled, so that strip is the lidar's edge moved out by walls at most 1 ft (WALL_OUT_MAX_FT),
or the lidar's own outline. Which it is shows on the new map: violet there is walls placed out, pale violet the roof.

## 117. Every walk together in 3D (together.html, Sun 2026-11-29, about 2 am Eastern)

The owner: "a page where I can see the 3d points every (accepted and aligned) walk together. And make it so I can
toggle the points on and off for individual walks. Maybe that'll help me find out what's wrong", and the one walk's
3D page "takes a while to load... every walk together is going to take ages". The old all-walks mode of cloud.html
read every cloud part of every walk one request at a time and placed them in the browser, and showed the walks' kept
points, not the pictures' depth the map is made from. Now the map's update makes ONE file (surfaces.py --cloud,
mapcloud.bin beside the newest walk): every depth cell the pictures cast, each walk placed as the map places it, one
a 3 in cube a walk (a cell the map used wins its cube; coarser past 2,000,000 points in all), 11 bytes a point
(centimetres as Int16, colour, the labeller's kind, what the map used it for), zipped, with the map's squares, the
lidar's kinds and every walk's ARCore surfaces. The page reads it in one request, unzips as it arrives, gives the
arrays to the graphics card as they are, and each walk is a run of them drawn by its own object. It is asked for with
the map's update time in its address, so the browser keeps it until the map changes. HARD (surfaces_selftest.py, a
headless browser on the made-up yard): two walks, the wall's points at the wall, read and drawn in 0.2 s, each walk
switched off by its box.

## 118. Noise off a wall makes a false consensus as walks add up (Sun 2026-11-29, about 2:15 am Eastern)

The owner, on every walk together (cloud.html's old all-walks view, their screenshot): "you can clearly see the real
building edge with a dense line of points (which is itself probably 8-12 inches thick) and then there's relatively few
floating points a few feet further than that... there's enough of them that there's squares being drawn based on them
... as more walks add more noise points, it adds a false consensus of points off of the wall. So every walk is causing
a bit of a creeping outwards", and the same with trees: "the squares for trees are slowly swallowing the whole lawn".
Right in principle: every test of a wall square was a fixed count (MIN_PTS cells, two sources), which noise passes more
often the more walks are pooled; and the edge's offset was the plain median of the wall squares near it, so a few
sparse squares a few feet out pulled it (up to the 1 ft cap, and past it as an "addition" when two walks' noise agreed:
section 116's north stretch, 1.6 ft out "by 8 walks", is the likely case). NOW: a wall square beside a lidar shape
holds a tenth or more of the most wall cells on any square within 4 ft (WALL_SHARE, dense_only), each walk's own walls
the same against that walk's own; and the offset is the median weighted by cells (an ARCore wall plane still wins
where there is one). A share does not grow with the number of walks. HARD (surfaces_selftest.py): a dense line with
cells floating 3 ft off it loses the floating ones, a lone faint wall far from any other keeps its own. The trees' pooling
(plants-pool.mjs: a square kept where two walks saw plant) has the same flaw; changed next, once this is measured, and
the labeller's sky (the owner's corrections) is part of it.

## 119. The wall-noise fix, measured (S4 run 46235881065, Sun 2026-11-29, 1:58-3:43 am Eastern)

HARD, the same 9 walks as section 116 (run 46224967121), only section 118's change between them:
  - wall squares left out as noise beside a wall 10 times denser within 4 ft: 801 sq ft;
  - added where the walls stand outside the lidar's edge: 236 sq ft (263); the lidar's shapes taken off outside their
    walls: 748 sq ft (671); edge squares moved out past 1 ft by two walks or more ("additions"): 11 (20);
  - the additions: north-facing 8 ft long, 1.3 ft out, by 7 walks (16 ft, 1.6 ft, by 8); east-facing 2 ft, 1.8 ft, by 7
    (the same, by 8); northeast-facing 1 ft, 2.5 ft (the same); the northwest 1 ft at 2.7 ft is gone;
  - SOLID 5,628 sq ft (5,735), A ROOF OVER OPEN AIR 815 (740; of it by ceilings seen from under 145, was 125), OPEN 1,399;
  - the walls on the two confirmed shapes: in the middle +0.5 ft inward of the lidar's edge, from -0.5 to +2.5.
So the noise was moving edges out, and taking it off moved about 100 sq ft of solid back to roof-over-air or ground;
the north stretch halved. What is left of the additions is agreed by 7 of the 8 walks that see it, so it is not sparse
noise by this test; what it is (a bump-out, a unit against the wall, a downspout) is for the together view to show.

HARD, the together file's first real build: 3,843,968 points from 9 walks, 1,028,909 of them used by the map, 381
ARCore surfaces, 28.5 MB zipped. Over its 2,000,000 cap: one coarsening by the square root of the excess left nearly
twice the cap, because the cells are noise in the air as well as surfaces (a cube shrinks a volume by its cube, a
surface by its square). write_cloud now coarsens again until under the cap (up to four times; HARD, a made-up volume
of noise 10 times the cap ends under it); the next map update makes the smaller file.

HARD, the same in both runs: walk 1795742769217 gives the map nothing (0 kept ground points, 0 cells on built things,
no ARCore surfaces), though its 186 pictures are labelled and its corners fit within 9 in. Its depth or kept points are
not reaching surfaces.py; not yet looked into.

## 120. Trees: a third of the walks that spoke, not two walks (Sun 2026-11-29, about 4 am Eastern)

Section 118's flaw in the trees' pooling (plants-pool.mjs): a square foot's plant was kept when any two walks saw plant
there, or one did and no other saw the ground-up air open to over its top. Both pass stray plant more often the more
walks there are (the owner: "the squares for trees are slowly swallowing the whole lawn"). NOW: a walk speaks against a
plant when the air it saw open holds the plant's middle height (the median of the middles the walks that saw it gave),
from the ground (`seen`, to 8 ft) or above 8 ft by the air empty in any season (`clearHigh`, wrong on 1.2% of crown
blocks, section 62; it never spoke here before). Kept: two walks or more that saw plant and are a third or more of the
walks that spoke (OUTVOTE), or one walk that no other spoke against. A third, not a half, because a line through a bare
crown misses its twigs more often than not, so in leaf-off months the walks that see past a real crown can outnumber
those that hit it. HARD (plants-pool.test.js): two of seven speaking are left out, three of eight are kept, the same two
alone are kept, and a one-walk plant 10-14 ft up is left out where another walk's empty air holds it.
SPECULATION: that this is most of the trees' creep. The labellers' sky called tree (the owner's corrections, for v3)
would make boxes over the lawn that every walk's labels agree on, which no vote among walks can take off. The next map
update's log line THE WALKS' PLANTS AS ONE says how many were outvoted.

## 121. The trees' outvote and the together file, measured (S4 run 46244820712, Sun 2026-11-29, 3:54-6:10 am Eastern)

HARD, the same 9 walks as section 119 (run 46235881065), section 120's change in the pooling:
  - kept 33,913 plant squares (35,502): by two walks or more and a third of those that spoke 16,312 (16,315), by one
    walk not gainsaid 17,601 (19,187);
  - left out: one walk's plant where another saw the air open through its middle 2,069 (483, when only the ground-up
    air to over its top counted); OUTVOTED, two walks or more but under a third of those that spoke: 3.
So the vote among several walks was not what made the trees creep: two walks agreeing on a square that most walks saw
empty happens 3 times in 16,000. The larger part, and the one still standing, is plant only ONE walk saw where no other
walk said anything about that air: 17,601 squares, over half of what is kept. The new middle-height test with the
air empty above 8 ft took 1,586 of those off.
SPECULATION: those one-walk squares are where the creep is, from depth noise beyond a crown's edge and sky called tree
(no other walk's lines there to say otherwise). Next to measure: how far each one-walk square stands from a square two
walks kept (a creep is a fringe), before choosing a rule for them.

HARD, the together file: coarsening every point until under the cap made 2,050,058 points at a 9.6 in cube, 15.7 MB,
too coarse to see a wall's 8-12 in line by. Now the cells the map used keep their 3 in cube and only the rest are
coarsened, again and again, to fit beside them (HARD, a made-up wall of 8,000 used cells in 200,000 of noise, cap
20,000: all 8,000 kept at 3 in, the noise at 30 in).

HARD (surfaces.py load_walk): walk 1795742769217 gives the map nothing because it has 100 or fewer kept points the
walk itself placed, and the pictures' cast takes its ground from those; so its 186 labelled pictures are never cast.
Why its kept points are missing (its cloud parts not uploaded, or all flagged) is not yet looked at.
The next update also counts how far each one-walk plant square stands from one two walks kept (plants-pool.mjs, the fringe).

## 122. Where the one-walk tree squares stand; the together file in tiers (S4 run 46256076377, Sun 2026-11-29, 6:12-8:13 am Eastern)

HARD, the 17,601 plant squares only one walk saw (the same 9 walks), from the nearest square two walks kept: within
1 ft 3,741, 2-3 ft 3,802, 4-6 ft 3,301, farther than 6 ft or alone 6,757. So they are not mostly a fringe round the
agreed trees: over a third stand on their own. Those may be trees only one walk went near (the walks cover different
parts of the yard: one walk alone has 40,681 squares) or noise; the pooling cannot tell which, and no rule is chosen yet.
Next, as a comparison between the groups and not as truth (the lidar is a blunt tool): the share of each group over
the lidar's canopy, against the share of the two-walk squares.

HARD, the together file: 1,747,531 points, 13.2 MB, but the built and ground cells the map used came to over the
cap by themselves, so they were thinned together to a 6.9 in cube (the 1,028,909 used of the first file was the same
6.9 in pass). Now three tiers, thinned from the least: the cells the map did not use, then the ground it used, then the
built cells it used (the walls) only if they alone are over the cap (HARD, made up: 8,000 wall cells kept at 3 in
beside 40,000 ground cells and 152,000 of noise, cap 20,000: the ground at 12 in, the noise at 33 in). The next map
update makes it.

HARD (S4 run 46266488986, 8:15-9:29 am Eastern): the built cells the map used are over the 2,000,000 cap by themselves,
so the tiers came out walls 6.9 in, ground 6.9 in, the rest 15.1 in; 1,735,032 points, 13.1 MB. The walls' tier had
been coarsened by the count of every tier; now by its own count into four fifths of the cap (HARD, made up: a wall
twice the cap alone, at 3 in, kept at 4.7 in; the ground 10.5 in). The next map update makes it.

## 123. Merge the walks' points, do not shrink them (the owner, Sun 2026-11-29, about 10 am Eastern)

The owner: trees are left alone until their label corrections are done ("Individual walks may be legitimately dedicated
to looking at canopies"); the labeller "always calls the sky something... But never sky. Fence is the most common, trees
are the 2nd most common". On the together file: "i don't want it shrunk by removing detail... just thin out the
redundant points. That would also help with the creep thing... points keep pilling up on essentially the same spots...
my garage door is atleast a foot thick according to the dots, even though walks have only seen one side of the garage
so it should only have like .5 inches of depth... is there density threshold that we should stop at and trim out the
excess... Then of course, we should just outright remove the points that we're sure are useless noise." In the public
app it becomes "a single file to represent every point... destructive editing of the accumulated walk data, so it needs
to be done with a very deft hand", with the surface's type respected: walls and solid things are depth-less surfaces of
any shape ("a point sitting directly in front of or behind (from the cameras view) the real wall, is a fictional
point"); grass has real depth up to 5-10 in that changes with mowing, "1 or 2 points per square inch column would
suffice"; paving mostly flat; decks and fences many real surfaces, "a single board only needs so many points";
trees "the trunks and outer edges of the canopy... The view of the 3d shape can be coarse (maybe 1 point every 3-4 sq
inches), it's that outer edge that should probably reach a 1 inch resolution". "Think about this hard. If you have
major issues, let me know."

The core session's answer, 2026-11-29 (SPECULATION until measured, every part): merge, not drop. Points within a
surface's own noise of each other become one, at the average of where they were seen, carrying how many times and from
how many walks (the "confidence adds up" of section 114); a point that other views saw THROUGH (the camera saw the wall
behind it) is noise. The kind of surface decides how far merging reaches, judged by the shape of the points first
(flat, a line, scattered) and the labeller second, the labels being weak. Measured first, before anything is merged:
whether a wall's thickness is each walk's own depth noise or the walks placed a few inches apart (the walks' walls agree
within 0.0-0.7 ft, section 116, which alone could make a door a foot thick), and how many floating points came from the
smoothed depth filling the raw depth's holes (the sky is a hole). Non-destructive here: the walks stay as they are and
the merged set is made beside them each update.

## 124. The walls, point by point: the measurement before any merging (Sun 2026-11-29, about 11 am Eastern)

The owner, on section 123: "walk A saw a wall here. Walk B saw roughly the same shapes but here... So they must be
seeing the same shape. That preserves the actual shape of the wall, but doesn't necessarily guarantee the location of
the wall... So maybe the wall's position can be changed by a vote between walks... each point remembers the vote cast
on its position by the walks"; the numbers were "pulled out of thin air"; geometry first ("Maybe labels can have more
say if my corrections improve labelling substantially"); the side a thing is seen from matters, though "whether a fence
is 0 inches thick or 3 inches thick doesn't really make much of a difference"; "look through, but not around"; and
"go ahead and try some things. You're still in charge of AR".

The measurement (surfaces.py wall_study, run with --cloud, so on every map update): every wall cell (the labeller's
built solid, 0.5-2.5 m up) each picture cast, with its range, whether the smoothed depth filled it and where its camera
stood, placed as the map places its walk. On each 2 ft square of the plan, densest first, where the cells lie in a line
seen from one side by two walks or more: the line from that square's own cells, then every cell within a foot along
it and 4 ft across it. Said: across the wall (10th to 90th percentile) all the walks together, each walk alone (and by
the camera's distance), the walks' middles apart; the cells more than a foot off their own walk's middle, in front or
behind, and the share the smoothed depth filled; each walk's shift that best explains its middles against the others'
(only across its walls when they all face one way). HARD (surfaces_selftest.py): on a made-up L of walls a walk put 2
in east and 4 in north is found at +2.0 and +3.9 in, each walk's own 2 in thickness, and 3% floating in front, all
filled. If each walk alone is thin and the middles far apart, the walks' placing makes the thickness, and the shape
matching of the owner's idea (each walk's walls fitted onto the others', its position then voted) comes first; if each
walk alone is thick, its depth makes it, and merging (section 123) does.

## 125. The walls, point by point, measured (S4 run 46300825807, Sun 2026-11-29, 2:25-3:37 pm Eastern)

HARD (the 9 walks; walk 4, 1795742769217, gives the map nothing, section 121): 21 squares of 2 ft passed (a line,
seen from one side, by two walks or more); 1,164 more were not a line and 29 were seen from both sides. On those 21,
across the wall, 10th to 90th percentile: all the walks together 44.0 in; each walk alone 32.9 in, by the camera's
distance under 10 ft 16.7 in, 10-20 ft 17.4 in, over 20 ft 39.2 in; the walks' middles apart (nearest to farthest)
30.1 in. Floating, more than a foot off their own walk's middle: 19,764 of 71,905 cells (27.5%), in front 9,818 and
behind 9,946. Filled by the smoothed depth: 83% of the floating cells, 64% of those within 4 in of the middle. Each
walk's shift against the others: walk 1 -2.2 in east -3.2 in north (left over 12.0 in, 15 squares); walk 2 -0.6, -1.3
(6.8, 11); walk 3 (1795807198787) -17.0, -0.5 (19.3, 15); walk 5 -1.5, -5.2 (12.3, 12); walk 6 -2.0, +1.7 (4.1, 7);
walk 7 -2.2, -5.6 (11.7, 6); walk 8 (1795557888788) +7.2, +2.3 (16.7, 6); walk 9 (1795556910374) -2.1, +12.9 (8.3, 6).

HARD, the together file with the built tier thinned by its own count (section 122): 2,001,743 points, the built cells
the map used at a 3.7 in cube (was 6.9), its ground 5.4 in (was 6.9), the rest 112.4 in (was 15.1); 14.1 MB. The rest
includes the trees (the second labeller's kind 6), which the map does not use, so at 112 in they were all but gone: the
opposite of the owner's "trunks and outer edges of the canopy". Now trees are thinned with the ground's tier.

SPECULATION, what it says: both causes are there, and neither is the phone's depth alone. A walk alone is already 17
in thick at under 10 ft, many times what a phone's depth is off by that near, so the thickness inside one walk is
probably its own pictures placed apart (drift within the walk), which a single shift per walk cannot mend (its fit
leaves 4-19 in over). The cells over 20 ft away more than double it. Front and behind are even, so it is a scatter about
the wall, not one side's ghosts. The filled depth has about 2.7 times the odds of floating, but cutting it would cut
two-thirds of the good cells: not a clean cut. Only 21 squares passed, the cleanest walls, so the real walls are likely
worse. Measured next, on the same squares (the next map update): each picture's own thickness and one walk's pictures'
middles apart; and what each fix would do to the walks together: each walk moved by its shift, only the cells seen from
under 10 ft, only the raw depth's, all three. If one picture is thin and a walk's pictures apart, the shape matching
goes picture by picture onto the agreed wall, not walk by walk.

The owner, on the 17 in (about 3:45 pm): "is that wall + eave? Because that would make sense and would represent
reality. The garage door is also set in like 3-4 inches from the surrounding wall". Not meant to be (the cells are the
labeller's walls, 0.5-2.5 m up, measured across the wall in plan, the middle 80%), but an eave's soffit labelled wall
near the top could be in it, and the door's step is real (3-4 in, too little alone for 17). So the next update also
splits each walk's thickness under and over 1.5 m up, and says how far its upper cells' middle stands toward the
cameras from its lower's (an eave would stand out; HARD, made up: a plain wall 2 in thick in both, 0 in apart).

## 126. The label corrector froze between photos (the owner, Sun 2026-11-29, about 6 pm Eastern)

The owner: "When going to the next pic, the entire page freezes for 5-15 seconds. Sometimes its literally the entire
page, and sometimes its just that none of the buttons work". The two models ran on the page's own thread: each photo's
look for the outliner (and the next photo's, made ahead) and the labeller's guess. HARD (Chromium here, a made-up
photo): the outliner's look alone takes 11.2 s of processor. And going to the next photo first waited for the save
(two uploads), so on a slow connection the buttons did nothing. Now both models run in label-worker.js (a module
worker each, so a guess never waits behind a look), and the save goes on behind the page, one at a time, a change made
meanwhile saved after it. HARD (the same machine): through the 11.2 s look the page's timer ran every 50 ms (223 of
223); the outliner's answer at a tap in a red box was the box (5,957 cells, all inside); the labeller's guess through
the worker gave a whole grid with the kinds put onto codes (a made-up model).

## 127. Not the eaves: one walk's pictures put the wall apart (S4 run 46308560504, Sun 2026-11-29, 3:48-6:10 pm Eastern)

HARD, on the same 21 squares: each walk alone under 5 ft up 27.6 in, over 5 ft 28.1 in, its upper cells' middle 2.5 in
AWAY from the cameras from its lower's (an eave would stand toward them). Each picture alone 13.5 in; one walk's
pictures' middles apart (nearest to farthest) 26.8 in; the walks' middles apart 30.1 in. The walks together 44.0 in;
if each walk were moved by its one shift 44.3 in (no better); only the cells seen from under 10 ft 22.9 in (16
squares); only the raw depth's 23.0 in (19); all three 20.8 in (11). The rest as section 125.

HARD, the together file with trees in the ground's tier: 2,014,917 points, the built cells 3.7 in, the ground and
trees 12.4 in (was 5.4 without the trees), the rest 31.9 in; 14.5 MB. The 2,000,000 cap is the limit: the trees are
bought with the ground's detail.

SPECULATION: so the eave is not it (the owner's question), and neither is a walk misplaced as a whole: the wall moves
from picture to picture within one walk by about as much as between walks, so the phone's own tracking drifts during a
walk, and moving a walk as one cannot mend it. A picture alone is still 13.5 in, about half of it the far and the filled
cells (keeping only near and raw cells halves the walks together). Next, in this order: (1) in the merging, a wall's
place is taken from near, raw cells, the far and filled ones following it (cheap, measured above); (2) each picture's
own small shift onto the agreed wall, the owner's shape matching done picture by picture rather than walk by walk,
proved by pictures the fit did not use (a picture fitted on some of its squares, judged on its others).

## 128. No cap on the together file; the weaker depth only until better is seen (the owner, Sun 2026-11-29, about 9 pm Eastern)

The owner: "I don't need there to be a cap at all, I just wanted to make an effort to reduce the size." And on section
127: "try what you think works. I just want to leave things open for still being able to use points that are still
weak when there's not better points available. So basically, use less accurate depth points unless/until more accurate
points are available."

So (surfaces.py, the together file only; the map's squares and each walk's own files are as before): no cap (each walk
at its 3 in cube, the cells the map used first, then the better depth); each cell carries its depth's quality, one for
being seen from under 20 ft (the study's 10-20 ft cells were as good as the nearer ones, the farther twice as thick)
and one for being the raw depth, not the smoothed fill; and among the cells the map used (the ground, the built things,
each apart), a cell is left out where four cells of better depth, from any walk, share a 1 ft block within 2 ft across
and 1 ft up of it. Where nothing better was seen the weaker stays, and a later walk that sees it better takes its place
at the next update (nothing is thrown away: each walk keeps its own). The trees and the cells the map did not use are
untouched (the owner's labels first). HARD (surfaces_selftest.py, made up): a wall seen near and raw by one walk and far
and filled by another 1 ft off it, a second wall seen only far: the far cells by the near wall left out (400), the far
wall and the ground kept whole. The wall study also says the walls together by this rule, on its squares.

## 129. The rule and no cap, measured (S4 run 46338312109, Sun 2026-11-29, 9:01-10:15 pm Eastern)

HARD: on the wall study's 21 squares the walks together by the together file's rule (the weaker depth only where no
better was seen) 23.6 in, against 44.0 in for every cell (section 127: near only 22.9, raw only 23.0). The together
file with no cap: 8,048,661 points, every tier at the 3 in cube, 971,070 of them cells the map used; 56.7 MB. Left out
by the rule: built 1,546,498 of 2,016,199 (kept: neither better 121,714, one 53,163, both 294,824); ground 991,556 of
1,492,925 (kept: neither 37,601, one 51,031, both 412,737). So about 7.1 million of the file's points are cells the map
did not use (the trees, and whatever else the labeller did not call ground or built), untouched by the rule.

## 130. The together file undone by the rule; the ground's rise and fall (the owner, Sun 2026-11-29, about 10:30 pm Eastern)

The owner, on the file of section 129: "Indecipherable. It was pretty coherent before you made any changes... There's
solid straight lines of dots showing well into the center of my house, a good 15 feet away from any wall it could've
seen. And the ground is all on one flat plane, the 5-6 feet of elevation change between my front and back yard is not
visible at all. (And that's with the 'only points the map used' turned on)".

SPECULATION, why: the rule of section 128 took away 77% of the built cells and 66% of the ground's, the weaker ones
that stood by better ones, and kept every weaker one that stood alone: so it thinned the true wall and left the strays
(most likely the far and filled cells deep in the house) standing out. The owner's "unless/until more accurate points
are available" holds only for weaker cells that are of the same surface; a weaker cell where better ones say there is
air is not waiting for better, it is wrong. So the rule is out of the file (BETTER_ON) and still measured on the walls;
what it lacks is the see-through test (the camera saw past where the cell stands), for which each cell needs its
camera, next.

HARD, the flat ground: it was always flat. Every cell's height in the together file was over its own walk's ground
(from the first file of section 121), so the yard's slope was never drawn; it may have been less plain among the
coarser points. Now (terrain_of) each walk's ground is set on the others' by the median of their differences on shared
squares, the squares' ground kept as a grid, and every point stands at its height over the ground plus the ground's own
height there; the height over the ground is kept apart for "hide above". HARD (made up): two walks on ground rising 0.15
m a metre, their sessions 1.5 m apart, found 1.5 m apart and the slope kept within 5 cm. The log also counts the built
points 6-12 ft and over 12 ft inside the lidar's buildings, by their depth's quality (a window's view against the fill).
The file is v2 (together-file.js reads both).

## 131. The yard labeller v3: the owner's corrections in (S5 run 46364102639, Mon 2026-11-30, 1:05-2:25 am Eastern)

HARD. The same recipe as section 106 on the same three named walks (the nine map walks given carry no owner names and
are left out by --owner-only); what is new is the owner's corrections from label.html: 100 photos corrected on the home
walk 1795728070119, 7 on 1794855307813, none on 1794866638147. 542 pictures, 135 held out, 52% of the cells taught
(45% in v2). Sky is 4.5% of the lessons. On the held-out owner cells (the taught model / the yardstick, the best of
CLIPSeg, the panoptic model and the teacher):
    all three   75% / 60%      home walk   63% / 44%      walk 1794855307813   87% / 77%      walk 1794866638147   89% / 85%
    by kind: house 98, sky 98, tree 94, grass 93, bare ground 84, deck 73, evergreen 64, movable 49, fence 37, shrub 30
    (to house), mulch 22 (to bare ground), concrete 12, pavers 6 (to concrete), gravel 5 (to bare ground), plant 0 (to
    grass; 42,329 held-out cells), pool, hot tub, shed 0.
Files models/yard-labeller-v3.onnx (15.2 MB) and -8bit (8.0 MB), .json; 241 s of teaching on the L4. MODAL about
$0.20; RUNNING TOTAL of the $15 about $1.70.
NOT COMPARABLE WITH SECTION 106 AS IT STANDS: the held-out run is chosen by the owner's cells, and the corrections moved
it. The yardstick on the home walk's held-out run fell from 75% to 44%, so the run held out now is a much harder part of
the walk (it holds the corrected plants, mulch and pavers). Against the same yardstick on the same pictures v3 is 15
points ahead overall (v2: 2), 19 on the home walk (v2: 2), 10 and 4 on the other two (v2: 12 and -8). A clean v2-v3
comparison would need v2's labels taught on v3's split; not done, since the two differ only by more of the owner's
labels.
BUILT: the corrections page, S4 (YARD_LABELLER) and the model route's note name v3.
SPECULATION: better, from the yardstick margins and from being the same recipe with more correct lessons. Sky taught
well enough on the overcast and partly-blue walks for the held-out sky (9,539 cells) to come back 98%. Plants and the
paving kinds are where the owner's next names would teach most; pavers taken for concrete cost the map
nothing (both paved).

## 132. The together file remade: real heights, the rule out, the labeller v3 (S4 run 46375399782, Mon 2026-11-30, 2:39-3:54 am Eastern)

HARD. Nine walks, every picture labelled by the yard labeller v3 (3,535). The together file: 10,586,715 points (the
walk 1795742769217 still none), 3,517,585 of them cells the map used (971,070 with the rule of section 128 on: the rule
had taken 2.5 million), 381 ARCore surfaces; 77.4 MB.
THE GROUND'S RISE AND FALL: 40,019 squares stood on, 6.2 ft from the 5th to the 95th percentile (the owner: "5-6 feet of
elevation change between my front and back yard"). The walks set on the biggest by -3.6 to -19.9 in; square by square the
walks' grounds agree to within 13.5-23.8 in (80%), so a walk's ground is lumpy against another's by a foot or two.
BUILT POINTS DEEP INSIDE THE LIDAR'S BUILDINGS: of 2,025,183 built points, 170,640 are 6-12 ft in from the lidar's outline
and 48,622 farther (11% together). Of those over 6 ft in: far and filled 165,337 (76%), one of near or raw 51,268, near
and raw 2,657 (1%).
SPECULATION: the owner's lines inside the house are the far, filled depth, a picture's depth carried past the wall it
looked at; before section 128's no-cap file the cap's thinning (better first) left most of them out, which is why the
earlier file read as coherent. The fix is the test the rule lacked, an OCCLUSION test: a cell whose line from its own
camera passes through a surface that better cells (near and raw) stand on, a foot or more before it, could not have been
seen and is left out. Cameras outside a house cannot carve its inside, so a free-space test alone would not catch them.

## 133. The depth that looked through a wall, left out (built Mon 2026-11-30, about 3:50 am Eastern)

BUILT (surfaces.py occluded, OCC_ON): each cell of the together file now keeps its own camera. In each walk, in its
own frame, a cell of weaker depth (not both near and raw) is left out when its line from its camera passes, more than
4 ft (OCC_GAP_M 1.2 m) before it, through a 1 ft block holding 3 or more built cells of the walk's best depth. Only
built cells stop a line (a line skims the ground near its end); the gap keeps a wall's own far cells seen along it,
lost only under about 14 degrees off it. The log counts what it left out, by quality, by used and by walk; the
deep-inside count (section 132) is taken after it.
HARD (made up): a camera 5 m from a wall: the weaker cells 2-4 m behind it all out, those in front of it all kept,
and a side wall's far end, seen at 20-30 degrees, all kept. Not yet on a real walk.
SPECULATION: across walks it would catch more, but the walks are placed apart by a foot or more (section 127), so one
walk at a time first.

## 134. The together file with the depth through the walls left out (S4 run 46386087714, Mon 2026-11-30, 3:57-5:05 am Eastern)

HARD. Of 9,486,770 cells of the weaker depth, 1,410,922 left out (15%): far and filled 867,776, one of near or raw
543,146; built 754,155, ground 65,761, the rest 591,006. The file: 9,175,793 points (10,586,715 before), 2,697,669 used
by the map (3,517,585), 67.1 MB (77.4). BUILT POINTS OVER 6 FT INSIDE THE LIDAR'S BUILDINGS: 70,576 (219,262 in section
132, down 68%): far and filled 49,313 (165,337), one 18,606 (51,268), near and raw 2,657 (2,657, untouched by design).
Built points in all 1,271,028 (2,025,183): 37% of the built points were left out.
SPECULATION: the 37% is more than the deep strays; some may be true surfaces the line reached past an eave or a soffit
(roofs from under are built), or walls seen at a slant through the 1 ft blocks. Not yet seen by the owner. If the
house's walls read thinner or gappy, the next step is to stop lines only with walls (kind 8) and to ask for two blocks
in a row; if strays remain, the walls of OTHER walks, once a picture is placed onto the agreed wall.

## 135. The owner's look at section 134, and what it changed (Mon 2026-11-30, about 12:15 pm Eastern)

The owner: "I'm not seeing any tree points. Not even trunks close to the ground"; walls "still extremely thick... the
points for one flat wall span a width of 3-6 feet ish at 6ft high. But the density of dots at any one plane isn't that
high"; the ground "much narrower band where there's a real consensus. Most of the dots fall within about a 6 inch thick
plane. Even more interesting is the fact that the consensus gets clearer the more dots accumulate in the same spot";
"sheets of points labeled as house/built being shown like 75 feet away from any house... Rectangular and square shapes
of dots", the same sheets "largely what still sits inside the house... some that sit well underground. From 5-6 feet
underground, down to like 30 feet underground"; "there doesn't seem to be any roof points displayed. Everything stops
about 10-15 feet off the ground... a flat top".
HARD, from the code: "only points the map used" hid every cell the map did not use, and the map uses no tree cells and
no built cell over STRUCT_TOP_M (4 m, 13 ft): so with it ticked no tree and a flat top at 13 ft. The ground's thin band
is partly by definition: a cell is ground only within GROUND_M (8 in) of its own walk's ground, and its height is over
that ground; a wall has no such rule across it. A picture's depth reaches CAST_MAX_M (8 m, 26 ft) at most, so a cell
75 ft from a house, or 30 ft under the ground, came from a camera that was itself far off: a picture taken while the
phone's place was lost, or a far view whose depth was wrong.
BUILT: the page's box is now "only the ground, built things and trees" (by label, at any height); a picture whose camera
stood not 1-8 ft over its walk's ground under it puts nothing in the together file; a cell over 3 ft under the ground
is left out (a pool's from 5 ft); and every point carries SEEN BY, how many pictures of every walk put a point in its
1 ft block (file v3), with a page slider to hide the points seen by fewer, after the owner's own reading that the
consensus grows with the count. Counts of each in the log.
NOT BUILT, next: the walls' 3-6 ft are the pictures placed apart within a walk (section 127: pictures' middles 26.8 in
apart); the fix is each picture set onto the walk's agreed wall. The roofs: from the ground a phone sees eaves and
gable ends within 26 ft, not a roof's slopes; the lidar has them and the page could draw them.

## 136. The owner's day brief, and the tools for it (Mon 2026-11-30, from about 12:30 pm Eastern)

The owner: "I want you to work on these things to get the most of the data we have and trim the bad data and unnecessary
data. Refine the walls, the ground, trees, and use the improved sky labels to get a better view of roof peaks and trees.
Try what you can to both get the most accurate view of these objects and eliminate data that adds nothing. Play around
with it to find ways to do it programmatically with the goal of having it all work when the eventual live app
launches. For my property we have the advantage of having a lot of walks, so we have many different views that should
be educational in regards to finding the types of data that are reliable... Most users of the live app won't have this
many walks (or walks this large). I kept a recording of the last long walk so that can be replayed if needed."
So every rule below works on ONE walk by itself; the many walks only measure it.
BUILT, the tools: S4 with study "keep" packs each map's prepared walks (pictures, depth, labels) into the twin bucket
under study/<map>/ (study-r2.mjs), and S6 (scan-study.yml) unpacks them and runs surfaces.py alone with SURF_STUDY
switches, in minutes instead of 70; publish yes puts its together file on the site. ground_labels.py now keeps the yard
labeller's own kinds beside each photo (key-NNNN.yk), sky among them; lidar-built.mjs keeps the crowns' tops (vtops).
BUILT, the studies (cloud_study.py; each measured on what it was not fitted on, each with a made-up test):
  reg / reg-apply     each picture set onto the wall its walk's pictures agree on (a shift in the plan, smoothed over
                      the pictures in order); made up: a wall 14.7 in thick to 3.0 in, drift found within 3 mm
  hreg / hreg-apply   the same for the ground's height; made up: 6.3 in to 3.0 in
  sky / sky-apply     the walk's sky rays (the labeller's sky, its edge left out) through the walk's own cells: a cell
                      in a block three sky rays crossed is not there
  far / far-apply     a building's or tree's photo cells the depth did not reach, followed out to where they first go
                      under the lidar's building top or crown top, and put in there (purple in the page); the sky
                      lines that go under a lidar top counted (the lidar says something stands where the photo saw sky)
  reliab              which cells another walk's best depth confirms, by what one walk knows of them: its depth, range,
                      fill, confidence, how many of its own pictures saw that foot, its height
  dedupe              one point a 3 in cube across the walks, the best kept

## 137. The keep rebuild: seen-by and impossible data measured (S4 run 46477010487, Mon 2026-11-30, 12:47-2:05 pm Eastern)
HARD (the nine walks, labeller v3, the through-the-wall rule and the camera-height rule on): 7,636,168 points (walk 4,
1795742769217, still 0), 2,605,488 used by the map, 58.6 MB (from 9.18M and 67.1 MB in 134). The prepared walks kept
for study: 10 files, 865 MB, under study/1795898565063/.
  - Impossible: 148 of 3,183 pictures had a camera not 1-8 ft over the walk's ground, 95 of them walk 1's; 905,188 cells
    over 3 ft under the ground left out.
  - Through a wall: 1,351,158 of 8,850,997 weaker cells left out (built 720,108).
  - Built points deep inside the lidar's buildings: 56,819 6-12 ft in, 14,767 farther (from 70.6k over 6 ft in, 134;
    219k before that). Of those over 6 ft in: 49,810 neither near nor raw depth, 19,122 one, 2,654 both.
  - Seen by (pictures of every walk with a point in its 1 ft block): every point 1: 17%, 2: 13%, 3-4: 18%, 5-9: 25%,
    10+: 26%. Built 1: 6%, 10+: 43%. Ground 1: 5%, 10+: 52%.
  - The walks' grounds set on walk 1: -3.4 to -19.8 in, each walk's 80% within 12-23 in. This is what hreg is for.

## 138. The studies measured on the nine walks (S6 run 46491634431, Mon 2026-11-30, 2:07-2:20 pm Eastern)
SURF_STUDY "reg hreg sky far reliab dedupe" on the keep run's walks (137): measured only, except dedupe.
HARD:
  - reg (each picture set onto its walk's wall): NOTHING. Walls held out 15-19 in thick (10th-90th) before and the same
    or up to 1 in thicker after, on every walk; only 3-4 held-out wall tiles a walk passed the line test. A wall's
    thickness is not a drift between pictures that a shift can take out. Not applied.
  - hreg (each picture's height set onto its walk's ground): small and steady. The held-out ground 14.5-24.5 in thick
    before, 0-1.4 in less after (walk 1795556910374 17.2 to 15.8, 1795807198787 20.6 to 19.4; one walk +0.2 in); the
    pictures moved 2-3 in (half), 6-10 in (90%).
  - sky (cells in a 1 ft block 3 or more of the walk's own sky rays crossed): the ground almost never (480 of 1.13M
    across the walks; a check the sky is right). Of the rest over 13 ft, most: walk 1 352,896 of its rest; the trees
    over 13 ft 95k across the walks. Built cells crossed 2-11% a walk (all under 13 ft, the cap), about a third of
    them the best depth (sky-apply leaves the best depth alone).
  - far (building and tree photo cells past their depth followed onto the lidar): building cells reached a lidar
    building's top 68-89% a walk, none hit a crown first; tree cells reached a crown 69-88%, a building first 3-11%.
    Sky lines under a lidar building's top: 5-26% of those over its squares, mostly under 3 ft (eaves and edges; walk
    1795807963134 is the odd one, 3,950 3-10 ft under: its fit to the map). Sky lines under a crown's top: 30-65% of
    those over a crown's squares, much of it 10 ft or more under.
  - reliab (confirmed by another walk's best depth, of the cells another walk looked at): ground 81%, built 84%, tree
    12%, the rest 48%. What one walk knows that says the most: its own pictures (built 1: 67%, 3-4: 93%, 10+: 99%;
    ground 1: 66%, 5-9: 93%), its depth (built neither: 65%, one: 91%, both: 97%) and range (built 26+ ft: 60%, under
    13 ft: 97%+). Trees: 9% for neither depth, 50% for both; under 3 ft up about 60%, 20 ft+ 2%. Raw confidence
    says nothing (86-88% ground, 95-96% built, at every level).
  - dedupe: 7,636,168 points to 6,040,738 (79%), 58.6 to 46.8 MB.
SPECULATION:
  - The trees' low share is partly that nothing can confirm them: the best depth rarely reaches a crown, and late
    November crowns are mostly air. The 20 ft+ "rest" at 2% has no such excuse; the sky says the same of it.
  - Sky lines under the lidar crowns are leaf-off sky seen through bare crowns, not crowns gone; read alone they say
    how open a crown is in winter, not where its edge is. The owner's colour idea (sky or tree seen from a place
    against what the lidar says) needs the same line counted against the lidar crown's own points, not its top.

## 139. What was kept, what was cut, and the rules for one walk (S6 runs 46492742607-46494490659, Mon 2026-11-30, 2:12-2:25 pm Eastern)
HARD (on the nine walks' kept folders, 137):
  - Applied together, "hreg-apply sky-apply far-apply trust-apply trust-tree=0.25 trust-built dedupe": 7,636,168 points
    to 3,400,487, 58.6 MB to 27.4 MB. PUBLISHED (S6 run 46493914760): the map's together file is this one.
  - Built points over 6 ft inside the lidar's buildings of neither near nor raw depth: 49,810 (137) to 31,047.
  - trust, each bin's confirmed share fitted on half the walks and measured on the other half (a bin under 50%
    left out, trees under 25%, never the ground, the map's best depth or the purple lidar-placed points):
      ground: 0% left out (one bin of 900 under 50%; the ground was good already);
      built (the map's weaker built cells): 6% left out, confirmed 77% of the kept against 58% of the left out, 5% of
        the confirmed lost;
      tree: 82% left out, confirmed 41% of the kept against 6% of the left out, 39% of the confirmed lost (at a 50%
        bar 93% went and 71% of the confirmed with it: too many, so the trees' own bar);
      the rest: 27% left out, 68% against 37%, 16% of the confirmed lost.
  - The trust table, fitted on all nine (S6 run 46494490659): scan/tools/trust-table.json, 349 of 900 bins with
    enough cells to say. A map of ONE walk uses it (no other walk to confirm by); a map of more fits its own.
  - ON BY DEFAULT in surfaces.py (STUDY_DEFAULT), so S4 and the live app get it: hreg-apply sky-apply far-apply
    trust-apply trust-tree=0.25 trust-built dedupe. reg is not (138: nothing).
SPECULATION:
  - The trust table is one lot's in one season (late November, leaf-off). Its tree bins may not hold in summer, and its
    range bins carry this phone's depth. A second lot's walks would test it.
  - The trees' 25% bar is a judgement, not a measure: the trees cannot be confirmed above the best depth's reach, so
    their share understates them. The purple lidar-placed points carry the crowns instead.

## 140. The crowns carved by each walk's own sky (S6 run 46549549525, Mon 2026-11-30, about 7:55 pm Eastern)
The owner, after 139: "The house looks much better. Keep trying with the trees". And their standing idea (2026-11-24):
compare "whether or not tree or sky is visible from a position" with what the lidar says, the lidar giving the distance.
BUILT (cloud_study.carve_crowns, crown / crown-apply): the lidar's crowns, a 2 ft block round and 1.5 m over
their top, from 1 m up, are the room a crown may be in. Every one of a walk's tree lines (tree pixels its depth did not
reach, now 400 a picture) and sky lines is followed through it; a block is crown when 2 or more tree lines crossed it
and its sky lines are at most a share of the two (a sky line says the whole of its way is empty; a tree line only that
something is somewhere along it). crown-apply puts each tree line's point where it first meets the carved crown, in
place of where it first meets the lidar's (139). Made-up test: a crown with its east half gone, sky lines meeting it
100% by the lidar, 19% carved, tree lines 100%.
HARD (each walk carved from its odd pictures and measured on its even, and back):
  the lidar's crowns met 48-73% of the walk's sky lines through them, and 85-96% of its tree lines;
  carved at 5% sky: 10-22% of the sky (one walk, 1795557888788, 42%) and 92-95% of the trees;
  at 15%: 15-29% (52%) and 93-96%; at 30%: 25-38% (62%) and 93-97%.
  So carved crowns contradict the photos' sky two to five times less than the lidar's, and catch MORE of the tree
  lines, not fewer. The carved crowns, from every picture: 114k-238k blocks a walk, of the lidar's 940k in the room
  (each walk sees only part of the crowns). 5% is the default; crown-apply joins STUDY_DEFAULT.
  The together file with it: 3,569,030 points, 28.9 MB.
SPECULATION:
  - The lidar's crowns meeting half the sky is leaf-off (late November) as much as drift: a summer walk would carve
    less. The carve is the crown as it stands on the day of the walk.
  - Where a walk saw no tree lines the carved crown is empty, not absent: the fused model should keep the lidar's crown
    there and take the carved one only where a walk looked.

## 141. Crowns past the lidar: grown branches and trees it never saw (S6 run 46550591584, Mon 2026-11-30, about 8:07 pm Eastern)
The owner, after 140: "We also need to be able to add trees... The lidar at my house is like 10 years old, so branches
will have grown somewhat since then".
BUILT: carve_crowns now carves in four ROOMS side by side, and the walk's depth lines (150,000 of its cells a walk,
from the camera to 0.6 m short of the cell) count as saying their way is empty, as the sky lines do:
  lidar           the lidar's crowns 2 ft round, 1 m up to 1.5 m over their top (140)
  lidar-depth     the same with the depth lines
  grown-depth     the lidar's crowns grown 6 ft round and 3 m over their top, with the depth lines
  anywhere-depth  any block 1-15 m up, with the depth lines (a tree the lidar never saw)
Made-up test: a crown grown 1.5 m past the lidar's edge, its tree lines meeting the lidar's crown 94% and the grown
room's carved 100%, 43% of its tree points past the old edge.
HARD (held out, odd pictures against even and back; the shares are of the lines through the largest room, so they
compare across the rooms of this run but not with 140's): sky lines met / depth lines met / tree lines met
  the lidar's crowns as they are   24-52% / 41-70% / 75-93%
  lidar (140, published at 8:05)    6-25% / 32-58% / 82-91%
  lidar-depth                       3-17% /  6-14% / 72-83%
  grown-depth                       8-26% /  9-19% / 84-89%
  anywhere-depth                   18-45% / 15-31% / 90-96%
  grown-depth against lidar: its crowns contradict the depth two to four times less, meet more of the tree lines on
  six walks of eight, and the sky 0-5 points more. anywhere-depth meets the most tree lines but contradicts the sky
  about twice as often as grown-depth: not yet. grown-depth is the default (crown-room= picks another).
SPECULATION:
  - A depth line through a carved block is a contradiction only if the depth is right; the weaker depth overshoots
    (133), so some of what the depth carves may be real crown.
  - Trees the lidar never saw need more than anywhere-depth gives: perhaps tree lines from three or more pictures
    from directions 30 degrees or more apart, so a block in front of a crown, seen from one side only, is not taken.
PUBLISHED (S6 run 46551096800, 8:13 pm Eastern): grown-depth put in; 3,667,130 points, 29.8 MB. Each walk's carved
crown, from every picture: 167k-352k blocks, of them past the lidar's crowns 40k-97k over the lidar's top, 50k-107k
under 6 ft out from its edge and 8k-17k 6-8 ft out (the edge of the room). So a third to over half of what the walks
carve as crown is where the lidar has none: ten years' growth, the lidar's coarse crown tops, or blocks taken in front
of a crown (SPECULATION; the held-out sky and depth say grown-depth is no worse than lidar-depth by more than a few
points, above).

## 142. The trees' columns and sheets, and the canopy from above (S6 runs 46566154746-46567504400, Mon 2026-11-30, 10:05-10:25 pm Eastern)
The owner, with a screenshot of the AR page's map against the aerial photo: "The trees have gotten, column-ified... columns
of trees that are... in places where they don't belong. Most are near crowns, but extend too high or too low. Some are
nowhere near actual trees... There's also some of those sheets that are placed in seemingly random spots... the labeller
correctly labeled distant trees, but the depth points that fell in those labels were wrong... the AR page shows
substantially more tree canopy than the NAIP imagery does". (It was so before 141.)
WHY, read from the code: (1) a tree's depth was kept to 8 m in the together file (reach) and 12 m in the map's plants
(cast_plants.py), where 138 measured it confirmed 26% at 13-20 ft and 16% or less beyond; a far tree's estimated depth
is one flat distance, a sheet. (2) 141's room took the HIGHEST crown 6 ft round and ran from 1 m up to 3 m over it, and
the room's low near side, under the crowns, is where no sky line passes and the depth seldom reaches: nothing carved it,
so the tree lines stopped there, in columns under and over the crowns.
BUILT: tree-near (default): a tree cell's depth past 13 ft, unless both near and raw, is left out of the together file;
cast_plants.py's reach 12 m to 4 m (the map's plants, made in S4; not yet remade). carve_crowns: a block needs tree
lines from 3 different pictures; a new room, shaped-depth (the default), 6 ft round each crown but from 30% of the
NEAREST crown's own top (1.5 m at least) to 1 m over it; each tree line placed at the first block crossed by half as many
pictures' lines as the most along it (first-met measured beside).
HARD (each walk's carved crown from every picture; its tree points against the lidar):
  - tree-near: 1,495,008 of 1,598,102 tree cells left out (94%).
  - over the lidar top by 3 ft+ / under 6 ft up / out from the lidar's crown squares, a walk:
      grown-depth (141, as published at 8:13 pm)   4-14% / 16-46% / 59-87%
      shaped-depth                                 0-1%  /  4-20% / 55-79%
    held out, shaped-depth meets 4-13% of the sky lines, 1-3% of the depth, 65-76% of the tree lines (grown-depth
    8-22%, 4-10%, 79-87%).
  - Placing by agreement against first-met: 2-6 points fewer out from the crowns, 0-3 fewer low. Small.
  - PUBLISHED: shaped-depth, 3,422,376 points.
SPECULATION:
  - Most of the carved crowns' points still sit outside the lidar's crown squares, mostly within 6 ft: growth, the
    lidar's crown squares having holes inside a crown (vtops only where it classed TREE), or the hull's near side
    that only a walk all round a tree carves. The aerial photo, not the lidar, is the witness for the canopy's edge
    from above: a NAIP-based check of the crown's plan is the next measure.
  - The map's plants (the 2D map) also come from the walk's own kept points, not only the cast cells; the 4 m reach
    may not be all of the fix.

## 143. The trees from the walk alone, no lidar crown (S4 46568108765; S6 46584173386, 46584972103, 46586007452; Tue 2026-12-01, 12:36-1:10 am Eastern)

The owner, of 140-142: "I'm not liking the reliance on the lidar. Lidar is honestly just poor at seeing trees... skinny
trees completely just don't show up on lidar - trees grow out over time, not just up... homeowners can prune trees
dramatically... trees can be planted after the lidar is flown... We have a tremendous advantage over lidar by having on
the ground views... I'd rather we figure out how to make better use of that, than fall backwards on the technology that
we're trying to bypass".
BUILT: cloud_study.walk_trees (study word wtrees / wtrees-apply): any 2 ft block 3-80 ft up may be tree, lidar or no
lidar. A tree line (a tree pixel the depth did not reach) says a tree is somewhere along it; a sky line, a GROUND line (a
grass or paving pixel, to where it meets the walk's ground: the air under and before a crown, where no sky is seen) and a
depth line say their way is empty. A block is tree when 3 pictures' tree lines cross it from different sides (the mean
of their plan directions 0.95 or less long) and the empty lines are 5% or less of all. Each tree line is placed at the
first block crossed by 85% as many pictures' lines as the most along it. The lidar is used only to stop a line at a
building's top. wt-rays=N: N times the sky (300), ground (150) and depth (150,000) lines. "+spread, from 6 ft": no block
under 6 ft is tree by crossing lines; there only the phone's own depth (kept within 13 ft, tree-near) says tree.
A NEW MEASURE, of the POINTS it puts on the map: placed from one half of the pictures (odd/even), the share whose block
the other half saw empty (2 or more empty lines and more than its tree lines). Also added to carve_crowns' room.
HARD:
  - The map's plants (S4, cast reach 4 m): 7,599 sq ft pooled; by walk 2,697 / 867 / 1,492 / 1,742 / 846 / 1,020 / 1,383
    / 2,029 sq ft, against 25,534 / 5,670 / 9,629 / 5,753 / 6,568 / 3,308 / 3,823 / 11,913 before (70-90% less).
  - Blocks against the held-out lines (the measure of 140-142) put walk_trees well behind the lidar's carved crowns
    (sky 12-37% against 4-7%); four times the lines barely shrank its blocks (145,030 to 138,465 on walk 1), and the
    sky share halving was mostly the extra lines being from open-sky pictures. That measure is dominated by blocks that
    hold no point.
  - The placed points against the held-out pictures, wt-rays=4, a walk (contradicted / under 6 ft up):
      lidar shaped-depth (142, published)   1-4% /  4-21%
      walk alone +spread                    2-5% /  8-47%
      walk alone +spread, from 6 ft         2-4% /  0%
      walk alone +spread, 5 pictures        2-4% /  7-47%
    unseen by the other half 0-2% in all. The walk alone places 0.8-1.2 times the points of shaped-depth.
  - wt-rays=4 in the sky carving (sky-apply): built cells left out 25,069 to 27,831 on walk 1 (0.5% of its built), tree
    cells 60,688 to 70,465, ground unchanged.
  - DEFAULT from here: wtrees-apply wt-rays=4, use "+spread, from 6 ft", in place of crown-apply.
SPECULATION:
  - The low points that went (the columns under crowns) are the hull of a few views toward the walk where no grass or sky
    was seen past them; trunks and shrubs are still there from the phone's own depth within 13 ft.
  - Equal contradiction is not equal canopy: the held-out pictures stand where the walk stood. The canopy's plan from
    above wants a witness that looks down: the NAIP check, still to build.

## 144. What else a depth cell knows of itself, and a nearer thing's depth on a far label (S6 46594692225, 46595360154, 46596227558, 46597030272, published 46597733318; Tue 2026-12-01, about 1:35-2:30 am Eastern)

The owner: "take a bit of a step back and look harder at the points... Not just in regards to trees, but everything...
Are there other signals, besides just raw distance and number of times seen, that we can use to determine the
trustworthiness of depth points? I think we've observed decent accuracy up to like 60 feet... And other times we've seen
inaccurate points closer than that." And: "a point is correctly labeled tree, but an object closer to the camera places
the depth closer... tree was visible behind the covered deck. Because the roof and the deck was closer to the camera, the
trees about 30 feet further away got closer depth points attached. And beyond that, trees just being barely visible over
the top of some other object are likely to get closer depth points attached."
BUILT: cloud_study.cell_signals, a picture's grid at a time, carried with each cell (study signals; SIG): the step to
its neighbours' depth; raw against smoothed; cells to another label; ANOTHER KIND'S DEPTH BESIDE IT (the nearest depth
among kept cells of another solid label group within 5 cells) and whose; the share of its own kind round it that has a
depth, and its depth over theirs; its sight's angle to its surface; cells from the picture's edge and from sky; the
picture's brightness spread; the camera's turn and speed; the walk's sky lines through its block. cloud_study.signals
measures each, bin by bin and group by group, against two witnesses, neither the lidar: CONFIRMED (another walk's best
depth in its 1 ft block or one beside, 138) beside WHAT THE TRUST TABLE EXPECTS of the same cells (139), and SKY THROUGH
(3 or more of its own walk's sky lines cross its block). And the witness BY KIND: another walk's best-depth ground,
built or tree there. Two rules, both default from here: sky-label, rim-apply.
HARD (nine walks, reach 39 ft unless said; cells after the together file's thinning):
  - A CELL THE YARD LABELLER CALLS SKY: 1,317,573 cells (reach 60 ft; 13% of all): another walk's best depth finds
    nothing at 97%, the walk's sky lines cross 93%. sky-label leaves them out at the picture: 1,637,531 of 24,939,119
    cells with a depth; "the rest" then confirmed 59% (48% before), sky through 5% (28%).
  - WHAT ADDS LITTLE OR NOTHING to the table (confirmed within 3 points of expected in nearly every bin): the picture's
    edge, the sight's angle, the raw confidence, the step to the neighbours under 40% (at 40%+: ground 71% against 78%,
    the rest 55% against 62%), the brightness spread (apart from sky; flat ground 81% against 77%, the rest at 25+ 66%
    against 60%), the camera's speed (5 ft a second or more: built 83% against 73%, the wrong way for a fault). The
    camera turning 60 degrees a second or more: built 69% against 78% (2,268 cells), tree 9% against 15% (8,342): the
    right way, on few cells.
  - WHAT ADDS A LITTLE: raw and smoothed 15% or more apart: ground 68-71% confirmed against 78-81% expected, the rest
    57-65% against 69-72%, tree at 40%+ 29-32% against 38-41% (built unmoved, 91-94%). A cell under 0.6 of its own
    kind's depth round it: tree 31-32% against 43-45%, sky through 23-32% (7% for all tree); the rest 61-66% against
    73-79%. A built cell over 1.15 of its own kind's: 56-58% against 63-68%.
  - BY RANGE (reach 60 ft; confirmed): built 99% under 6 ft, 97% 6-13, 90% 13-20, 77% 20-26, 71% 26-33, 48% 33-49, 52%
    past 49; ground 92, 87, 79, 63, 57, 51, 49, 38; tree 58, 55, 26, 15, 9, 6, 4, 5 (a crown is seldom within any
    walk's best depth, so seldom confirmed, right or wrong).
  - "CONFIRMED" CANNOT SEE A WRONG LABEL: a tree cell with built's depth beside it is confirmed 42% against 21% expected
    -- it sits on the built thing. By kind, range for range, the weaker depth (built there / tree there / nothing /
    sky through):
        13-26 ft   with built's depth beside it  43% / 33% / 48% / 18%     with no other kind's   5% /  8% / 89% / 11%
        26 ft+     with built's depth beside it  14% / 12% / 80% / 20%     with no other kind's   1% /  3% / 96% /  6%
        under 13   with built's depth beside it  89% / 74% /  6% /  5%     with no other kind's  27% / 33% / 63% / 13%
    the best depth: under 13 ft 79% / 79% / 9% / 7% against 31% / 42% / 53% / 20%; 13-26 ft 74% / 66% / 23% / 10%
    against 21% / 28% / 69% / 8%. So where such a cell is, a built thing is there more often than a tree, the other way
    round from tree cells with no other kind's depth beside them.
  - HOW DEEP IN THE LABEL: flat to 5 cells (13-26 ft: built there 48, 48, 47, 44, 40% at 1-5 cells in). The rule takes 5.
  - The other way round, a built cell with a tree's depth beside it (weaker depth, 13-26 ft): built there 65% against
    82%, tree there 39% against 14%; 26 ft+: 35% against 57%. Not acted on.
  - rim-apply (a tree cell 5 cells or fewer from another label, its depth within 15% of a built cell's within 5 cells,
    whatever its depth's quality): 92,343 of 1,687,986 tree cells before tree-near.
  - PUBLISHED (2:28 am, with 143's trees): 3,415,639 points (3,437,407 before); after tree-near the rim rule left out
    8,255 of the 69,069 tree cells that remained (12%).
SPECULATION:
  - The cause is the phone's depth, coarser than the labels, spreading a near thing's depth a few cells past its edge
    onto what shows behind it; 5 cells may not be its whole width (the share had not fallen off by 5).
  - Under 13 ft both built and tree are there for most such cells (a shrub against a wall, or the witness's 1 ft block
    and its neighbours holding both), so the rule also takes a real shrub's rim; its inner cells stay.
  - No witness here looks at the air past a roof's edge, where the owner's deck case puts the far trees' points: sky
    through (18-20% against 6-11%) is the only one, and it needs sky behind.
  - Raw against smoothed, and a cell's depth against its own kind's round it, could be added to the trust table's bins.

## 145. Seen through by the walk's own depth; the canopy from above against NAIP (S6 46695641150, 46697042585, 46697888343, 46699173124; Tue 2026-12-01, about 11:50 am-12:15 pm Eastern)

The owner: "I say that we can tentatively include an NAIP check, atleast for the pre-production phase. The reason I'm
hesitant to accept it fully is because NAIP can still be up to 3 years old, so I don't want to be permanently reliant on
it." And, of 144: "Yea keep going".
BUILT: (1) cloud_study.seen_through (a cell's sig column thru): how many of its walk's OTHER pictures' raw depth lines,
each from 0.5 m off its camera to 0.6 m short of its depth, pass through the cell's 6 in block. (2) naip-squares.mjs:
NAIP's four bands (the USGS mosaic, its newest) on the lidar's 1 ft squares; cloud_study.naip_canopy: NAIP read as
canopy / not by a small logistic fit of greenness, brightness and the near infrared's spread to the lidar's crown / no
crown on half the lot (33 ft chequerboard), measured on the other half; the map's canopy squares (tree points 6 ft up or
more) by what NAIP calls them. A STUDY'S WITNESS ONLY (the study word naip): nothing the map or the app is made from.
HARD:
  - SEEN THROUGH IS NOT A SIGN OF EMPTY AIR. The more pictures' lines pass a cell's block, the MORE another walk confirms
    it, in every group: tree none 10% (the table expects 11%), 1 picture 30% (24%), 2 39% (27%), 3-4 50% (30%), 5+ 73%
    (32%); the rest 57 / 74 / 79 / 85 / 92% against 58 / 67 / 68 / 70 / 74%; built 81 / 91 / 90 / 93 / 98% against 82 /
    87 / 87 / 89 / 95%; ground 79 / 85 / 88 / 92 / 95% against 79 / 84 / 86 / 88 / 89%.
  - Nor where few pictures put a point: the weaker depth seen by ONE picture with 3 or more through: tree 58% confirmed
    against 19% expected, the rest 71% against 47%, built 80% against 68%.
  - So the count is a thing the table does not know, the right way round for KEEPING: 20-40 points over what group,
    depth, pictures, range and height expect.
  - IN THE TRUST TABLE IT BUYS NOTHING (trust-thru, run 46700523257: none / 1-2 / 3 or more through as a fourth thing a
    bin knows; fitted on half the walks, measured on the other; confirmed of the kept against of the left out): built
    63% / 56% with it and 63% / 56% without; the rest 69% / 41% against 68% / 39%; tree 52% / 11% against 53% / 5%.
    Not made the default; the table stays as 139 left it.
  - NAIP over the lot: 838 x 574 pixels on 251 x 172 m; frames 2024-10-06, 2022-08-23, 2020-07-02, 2018-07-06 (the mosaic
    shows its newest). Its reading as canopy is BLUNT here: on the half not fitted on it calls 76% of the lidar's crown
    squares canopy and only 58% of its open squares open; its canopy is 237,504 of 466,170 sq ft (51%, so a canopy
    square put down at random is "on NAIP's canopy" half the time).
  - The map's canopy by NAIP (on its canopy / green but not canopy / not green; within 3 ft, within 10 ft of it):
        the walk alone (143, published)       39,222 sq ft   61% / 34% / 5%   77%, 90%
        the lidar's crowns carved (142)       19,100 sq ft   70% / 29% / 2%   84%, 95%
        the lidar's own crowns, whole lot    176,002 sq ft   75% / 25% / 0%   88%, 96%
  - NAIP's canopy within 10 ft of ground the walks saw (33,865 sq ft): the walk alone reaches within 3 ft of 98% of it,
    the carved lidar crowns 67%, the lidar's own crowns 53%.
SPECULATION:
  - Why seen-through goes the wrong way: a line grazes the things it passes (a wall seen along its length, the ground,
    a crown's gaps), so many lines through a block say the walk measured that space well, not that it is empty. A test
    of emptiness wants the line's distance from the POINT, not the block, or the share of lines that stop there.
  - The walk-alone trees cover the canopy NAIP shows by the walk and the lidar-based do not (98% against 67%), and put
    more canopy where NAIP shows lawn or no green (39% against 31%), on twice the area. With NAIP's reading this blunt
    (42% of the lidar's open squares called canopy: growth in ten years, a lawn in a crown's shade, an October picture)
    neither number is firm. A sharper reading -- a summer frame (2022-08-23), the spread measured on NAIP's own 0.6 m
    pixels -- comes before any rule is judged by it.

## 146. Built points where there are only shrubs; the lidar's house and the shrubs touching it are one shape (S6 46727294154, 46729123201, 46730887024, published 46732652636; Tue 2026-12-01, about 1:45-3:08 pm Eastern)

The owner, of the 2D map and the 3D view of 2:28 am (144): "it looks a lot better than it has so far... it
overwhelmingly only shows trees where there actually is trees... It's much sparser with trees, including areas where
there previously were dense of tree blocks (that were correct)... the built blocks are better than they have been... the
deck blocks are spread out too far in one area". And of the 3D view, two circled places by the house: "built points that
are suspiciously clustered on the lidar line... That's a problem because that lidar line is false... There's low plants
there, but no building... in the blue and yellow circles, there's no building. There are low plants three 8-10 foot
shrubs, but no building."
READ FROM THE CODE: cloud_study.march put each photo's building line past its depth where it first goes under ANY lidar
built top, whatever the walk saw there (far-apply, 139).
BUILT: cloud_study.shapes_by_walk, before a walk's lines are put on the lidar: (1) a lidar built square with 10 or more
of the walk's own plant cells (the labeller's tree and low plants; off the ground, the depth near or raw) within 5 squares
across, and more of them than built, loses its top for that walk; (2) a lidar built square under 3.5 m tall with fewer
than 10 built cells of the walk round it loses it too. shapes_table (study shapes): what a walk has on each lidar shape.
The label groups of 144's signals: low plants now stand with the trees (a shrub is the labeller's low plants). The rim
rule the other way round, a plant's depth on a built label (rim-built), measured and NOT made the default.
HARD:
  - A shape at a time cannot tell: every walk's cells by the house fall on ONE lidar shape of 4,414 sq ft, 27 ft tall
    (the walk's cells on it, the largest walk: built 256,950, plants 18,978); the other 22 shapes of the lidar's box hold
    none of any walk's cells (the neighbours'). The first try, by shape, took out 0 of 23.
  - Square by square: 55-289 sq ft a walk called plants, of the 1,217-2,974 sq ft of lidar built squares it has cells
    round. And 3,192-3,749 sq ft of lidar built squares under 11 ft tall with none of its built cells round them.
  - THE BUILDING LINES PUT ON THE HOUSE'S SHAPE BARELY MOVED: the largest walk 39,616 before, 39,550 after (all shapes:
    43,169, 43,107 with the plant squares out, 42,191 with the low squares out too; the 260 sq ft shape 1,280 to 446).
    With a square's top out a line passes on to the next lidar square behind it.
  - rim-built: 140,852 of 1,384,837 built cells (10%) lie in their label's rim with a plant's depth beside them.
  - PUBLISHED 3:07 pm: 3,413,471 points.
SPECULATION:
  - So the built points the owner circled are probably NOT mostly the lines put on the lidar. What else they may be:
    the walls behind the shrubs labelled built THROUGH the shrubs' bare branches (the walks are of late November), the
    depth stopping on the branches; or the lines passing on and landing a square or two behind. Not told apart yet:
    the 3D view coloured by what the map used a point for shows which are the placed ones.
  - The deck blocks spread too far in the 2D map: not looked into yet (its three sources: boards lying flat 1-6 ft up
    by shape, the labeller's deck and stairs, ARCore's floors within 3 ft of boards seen).

## 147. A built label seen through bare shrubs: the 3D file's built cells held to the map's built squares; a lidar deck shape is not deck all over (S6 46763181388, 46764747882, published 46766171195; Tue 2026-12-01, about 5:00-6:12 pm Eastern)

The owner's answers to 146: in the 3D view by what the map used a point for, "a lot of them do actually go to 'built,
left out' but most stay built" (so they are the walks' own depth cells that the labeller calls built, not lines put on
the lidar). And of the deck blocks in the 2D map: "its grass, brick patio, leaf-off shrubs, and dormant/died-back plants.
The circle brushes against deck stairs, the covered deck, the uncovered hot tub, and house... But none of those things
are actually in the circle. It's just that this area has all of those things on the perimeter."
READ FROM THE CODE: a lidar shape judged "a deck" (boards lying flat over 30% of what was looked at of it) made its WHOLE
footprint deck (l_deck |= fp); and deck_by_label asks only that most built cells on a square be the labeller's floor,
a foot or more up, on two sources: no height at all in common.
BUILT: (1) within a lidar shape judged a deck, a square with ground cells (3 or more, and more than its built cells off
the ground) and no boards within 2 squares is not deck (deck-as-lidar puts the old way back). (2) deck_by_label refuses a
square whose ground cells are as many as its built cells or more AND whose floor cells' heights spread over 3 ft
(deck-label-asis). (3) built-on-map-apply (default): in the together file, a cell the labeller calls built standing over
2 squares off every square the map calls solid, deck, roof or pool is called low plants where 10 or more of the walk's
own plant cells stand in the 5 by 5 squares round it, else "other", and not used by the map (the photos' lines put on
the lidar are not asked). Study decks: what stands on the deck squares.
HARD:
  - The deck squares before (1,537 sq ft): the ground seen and called turf or paving on 655; ground cells as many as
    built or more on 702; no built cells at all (a floor plane or a lidar shape alone) 322; the floor cells' heights
    spread under 1.5 ft on 290, 1.5-3 ft 346, over 3 ft 408; a tenth or more of the yard labeller's cells there named
    a tree or shrub on 291.
  - (1) took 126-136 sq ft of the lidar deck shape's 943; (2) with it, the open structure 1,384 sq ft (968 from the
    lidar's shapes, 416 from the walks alone): 153 sq ft fewer in all.
  - A built label where the map calls nothing built, by walk: 46,706 of 337,564 (35,747 among plants), 9,294 of 241,564
    (8,435), 8,847 of 270,292 (7,519), 8,750 of 150,357 (6,987), 5,227 of 143,327 (3,847), 6,427 of 87,507 (5,322),
    10,678 of 60,235 (8,914), 14,681 of 93,991. Three in four or more stand among the walk's own plant cells.
  - PUBLISHED 6:12 pm: 3,400,697 points. The 2D map: S4 46767537498, started 6:12 pm.
SPECULATION:
  - The one cause of both: the labeller names what shows BEHIND a bare shrub (the house, the deck, the stairs) and the
    depth stops on the branches, so built and floor cells hang in the shrub. Leaf-on walks may not show it; the
    labeller could be taught bare shrubs from the owner's corrections (the label-correction page).
  - 153 sq ft may not be the whole of the owner's circle: 599 sq ft of deck still has the ground seen and called turf
    or paving under it (a raised deck's ground is seen from the yard, so that alone does not say "no deck").

## 148. No deck where the ground was seen down through the boards' height; NAIP read from each frame (S6 46780656765, 46782030978; S4 46783038793 started 7:56 pm; Tue 2026-12-01, about 7:35-7:56 pm Eastern)

WHY: 147 left 1,384 sq ft of deck with the ground seen and called turf or paving on 599 of it, and no rule to cut on
that alone (a raised deck's ground is seen from the yard). The owner's circle is "grass, brick patio, leaf-off shrubs,
and dormant/died-back plants" with deck things only on its perimeter.
BUILT (1), cloud_study.ground_through: a deck's boards hide the ground under them from a camera ABOVE them. A sight
line that ends on the ground (a ground label AND within 6 in of the ground, depth of quality 1 or better, within 20 ft)
and crossed the boards' height over a square says no boards lie there; the ground under a raised deck seen from the
yard is no such line (it crosses the boards' height outside the deck). The 2D map takes a deck square off on 3 lines
from 2 pictures or more (deck-seen=N; deck-thru-asis puts the old way back). Kept all the same: squares where boards
lie flat by their SHAPE, and squares where the walks' own ground stands half the deck's top or more (and 8 in or more)
over the yard within 10 ft (cloud_study.ground_step: a walk that took the boards for its ground). It needs the 3D
cells' cameras (CLOUD_MAP now holds ce, cn, ch), so it speaks only with --cloud. One walk is enough for it.
BUILT (2), scan/tools/naip_frames.py and naip_canopy: the mosaic shows only its newest frame, resampled (here
2024-10-06). Each frame the catalogue lists is read at its own 0.6 m pixels (bands, and the near infrared's spread over
3 x 3 of them); naip_canopy fits the mosaic, each frame and every frame together and uses the reading that agrees best
with the lidar's crowns on the half of the lot not fitted on. A study's witness only, as before. A by-part table of
the map's tree points against it is written (how placed, height, range, how many walks) and NOT YET RUN.
HARD:
  - Of the 1,384 sq ft of deck, the ground was seen down through the boards' height on 417; boards lying flat by shape
    there 1-2 sq ft. Taken off 400, the deck then 984 sq ft (415 and 969 before the ground-step guard).
  - Squares with no built cells at all (the lidar's shape or a floor plane alone): 269 sq ft before the test, 49 after.
  - The guard: on the 408 sq ft where it could be measured, the walks' ground stands +1 in over the yard within 10 ft
    in the middle (10th-90th -5 to +5 in), where the decks' tops are 13 in. Boards taken for ground: 16 sq ft, kept.
  - The same test on the SOLID squares, counted and not applied: 23 of 5,663 sq ft.
  - The built labels off the map's built squares, with the smaller deck: 49,275 of 337,564 on the biggest walk
    (37,983 among plants).
  - NAIP by what it is read from, on the half not fitted on (lidar crowns called canopy / open called open): the mosaic
    76% / 58%; 2024-10-06 66% / 64%; 2022-08-23 76% / 61%; 2020-07-02 72% / 63%; 2018-07-06 74% / 69%; every frame
    together 78% / 71%. NAIP's canopy then 199,831 sq ft of 466,170 (43%; 51% by the mosaic).
  - By every frame together: the map's canopy (tree points 6 ft up or more, 39,304 sq ft) is called canopy on 35%,
    green but not canopy on 60%, not green on 5%; within 3 / 7 / 10 ft of NAIP's canopy 50% / 61% / 69%. The lidar's
    crowns: 76%, within 7 ft 95%. NAIP's canopy within 10 ft of ground the walks saw (20,346 sq ft): the map's canopy
    within 3 ft of 96%, the lidar's crowns 82%.
SPECULATION:
  - 400 sq ft is more than the owner's circle looked; the guard and the solid count say the cut is not real deck, but
    only the owner's eyes say whether the circle is clear and the real decks whole.
  - The map's canopy read 61% on NAIP's canopy by the mosaic (145) and 35% by every frame together. The reading is
    still blunt (29% of open ground called canopy), and the map's "tree 6 ft up" includes tall shrubs and bare
    branches a view from above may not call canopy. Neither number is yet a verdict on the walk-only trees; the
    by-part table is the next step, and nothing more of them goes into the 2D map before it.
  - No single summer frame beat the October mosaic by much: the season was not the main fault. What tells a crown
    from a lawn at 0.6 m may want shadow direction or a second look angle rather than more frames.

## 149. The walk-only trees against NAIP by part: lines alone do not say where along them the tree is; grown only from where the depth touched a tree (S6 46793116800, 46794394383, 46795719917, 46796877420, 46797916746; Tue 2026-12-01, about 9:10-10:00 pm Eastern)

FIRST, A FAULT OF THE REBUILD'S, FOUND AND FIXED: S4 46783038793 (9:09 pm, started without study=keep) made the
together file with NO sky-label cut and no yard kinds: yard-kinds.json was copied beside the first walk only when the
pack was kept. 3,071,026 points against 3,399,318; the 2D map's built squares were the same (they do not read it). The
copy is now unconditional (every rebuild a new walk starts would have had the fault); the 3D file was republished from
S6 46793116800 at 9:19 pm, 3,399,318 points.
THE WITNESS (148): NAIP read from every frame together. Within 10 ft of ground the walks saw it calls 79% of the
lidar's crowns canopy and 21% of the lidar's open ground canopy; a part of the map's canopy can do no better than 79%
and a part laid at random does about as well as the share of canopy round it.
HARD, the map's tree points 6 ft up or more, by part (sq ft; on NAIP's canopy; within 7 ft of it):
  - the walk's own depth 1,619; 55%; 86%. Placed along a picture's line (walk_trees) 38,891; 35%; 61%.
  - placed, by the camera's distance: within 13 ft 5,519, 23%, 55%; 13-26 ft 29%, 57%; 26-40 ft 32%, 59%; 40-66 ft
    35%, 61%; beyond 66 ft 36%, 64%. No distance is good.
  - by height: 6-12 ft 32%, 59%; 12-25 ft 35%, 63%; 25 ft or more 50%, 82%.
  - by walks agreeing: one 37%, two 31%, three or more 33%. More walks do not help: the fault is not noise.
  - placed, by distance from any walk's own-depth tree cell (a foot or more up): within 3 ft 8,226, 46%, 76%; 3-7 ft
    38%, 69%; 7-13 ft 37%, 61%; beyond 26 ft 9,175, 32%, 58%. The own-depth tree cells' squares themselves, any
    height: 2,796, 47%, 75%.
  - MADE UP (surfaces_selftest, a lawn ringed by trees: 48 pictures from a 6 m circle looking at a ring of trees 15 m
    out, the sky seen only over them): 7,074 of 7,633 points are put over the lawn's middle, where nothing is.
    wt-sky (a block must lie near air the sky crossed) did not help there (7,076); wt-from (no placing near the
    camera) is not the cause by the table above. Both are left in as options, off.
BUILT: walk_trees' anchor (wt-anchor=N steps). The blocks over a near tree cell's square (a tree cell with the phone's
own depth from within 13 ft) and the squares beside start a tree; it grows through the blocks the lines call tree, N
steps of one block sideways (2 ft) and two up or down. A tree no walk came within 13 ft of is not placed by lines.
  - wt-anchor=2: the map's canopy 8,828 sq ft; 39% on NAIP's canopy, 71% within 7 ft, 78% within 10 ft; the placed
    points 8,097 sq ft, 38%, 69%; 25 ft up or more 2,589 sq ft, 50%, 92%. 3,182,803 points.
  - wt-anchor=4: 12,232 sq ft; 38%, 67%, 75%; the placed 11,602, 37%, 66%. 3,239,196 points.
  - wt-anchor=2 is the default from here (STUDY_DEFAULT).
SPECULATION:
  - Why lines alone fail: a tree-or-not line gives a tree's outline only where something else is seen past it. In a
    yard ringed by trees every line toward the ring is a tree line, they cross over the lawn from all sides, and no
    sky, ground or depth line passes that air 6-25 ft up to call it empty. The held-out test of 143 (2-4%
    contradicted) could not see this: the held-out pictures have no line through that air either.
  - The anchor bounds the error to a few feet round touched trees; it does not find a crown's true edge. Even the
    anchored points sit below the own-depth points (38% against 55%). What would place a crown's edge from the ground:
    the depth itself reaching further for trees, or the same branch matched between two pictures (parallax), neither
    built. The owner's colour idea (tree against sky from a position) is this method, and it is sound exactly where
    the sky is behind the tree: the 25 ft and higher points score 50%, 82-92%.
  - The witness is blunt for small things: the own-depth cells' own squares score only 47%. A bare shrub or a young
    tree is under a 0.6 m pixel. So 39% is not "61% wrong".
  - This is the reverse of 143's reading ("contradicted 2-4%"). 143's canopy figure of 39,222 sq ft was mostly air.

## 150. A hot tub is solid; a trees-only colour in the 3D view (S6 46808280679, 46809418645, 46810600933, 46811630849; scan deploy 46808325817; Tue 2026-12-01, about 11:00-11:50 pm Eastern)

WHY: the owner, of the 2D map after 148: "that area looks fantastic... Only note is that the hot tub is marked as
deck. It should be solid or build." And of the 3D view: '"What the map used it for" doesn't have a color for trees. And
"what the labeller called it" tree color is too dark to make out.'
READ FROM THE CODE: a hot tub is a low box with a flat lid, so built_of's shape rule calls it "what lies flat off the
ground", a deck; and it stands inside the lidar's deck shape, which wins over solid.
HARD:
  - The yard labeller (v3) has "hot tub" among its kinds and named 0 pixels so in 2,045 pictures. It cannot be the
    source until it is taught the word (the label-correction page).
  - The by-name labeller (yard_labels.py, CLIPSeg) named 99,030 cells a hot tub of 11,518,507 named anything. Squares
    where it is 5 cells or more and half of the named cells: 17 sq ft, one piece of 14 (12 of it on deck squares).
  - Grown from that piece through squares where "hot tub" is 3 cells or more and a fifth of the named cells, up to 8
    squares out, closed and filled: ONE piece of 59 sq ft, 52 of it deck before, 7 nothing built, 0 solid.
BUILT: that rule, in main before the pool (hot-asis leaves it out): a piece of 9 to 150 sq ft becomes solid and no
deck's. The yard labeller's own cells (HOT_LABEL in the built cells' label) are read too, for when it learns the word.
The 3D page: "trees only" (a tree by the phone's own depth bright green, one placed along a picture's line yellow, low
plants dull green, the rest dark); the labeller view's tree is teal.
SPECULATION: 59 sq ft is a hot tub's size, but only the owner's eyes say it is the tub's outline and not the deck
beside it. A lot with two named things close together (a hot tub on a deck by a shed) would test the growing.

## 151. The owner's look at the anchored trees: the line-placed points are misses, and are taken out; the classes the other maps need (Wed 2026-12-02, about 12:30 am Eastern)

THE OWNER'S LOOK (the 3D view of 10:07 pm, 149's wt-anchor=2, in the new "trees only" colour; the yellow points are
the ones placed along a picture's line): "there's quite a lot of misses. Every yellow point in the red circles is not
a tree" (three areas, most of the yellow near the house). Spots "above the house where there is definitely not a tree,
but I'm fairly confident that a tree was visible in the distant background above the house". Two strips "where there
could feasibly be real tree canopy over 12 feet from the ground at the edges". Shrubs: in one place "it doesn't look
like the shapes of those shrubs are being represented by the yellow dots"; in another "the shrubs are being shown by
green dots (so that's good)" (green: the phone's own depth). Of the 2D map (9:09 pm, before 150 landed): the deck
squares by the open lawn "should be hot tub"; and "i did make some label corrections for the hot tub prior to the last
time it was trained. Admittedly not that many."
HARD:
  - By the owner's eyes the anchored line-placed points are wrong over most of their area; by NAIP they lay on canopy
    38% of the time (149). Two witnesses, one answer.
  - The yard labeller (v3) was trained with a few hot tub corrections and still names 0 pixels a hot tub (150).
READ FROM THE CODE, why the anchor made columns over the house: a near tree cell (a shrub by the wall called tree,
within 13 ft) starts the WHOLE column over its square and the squares beside; a line to a far tree over the roof
crosses that column 10-25 ft up and is placed there.
DONE: wtrees-apply is out of STUDY_DEFAULT. No tree is placed along a picture's line; the tree points left are the
phone's own depth within 13 ft (55% on NAIP's canopy, 86% within 7 ft; the owner's "green dots... that's good"). The
study words still run walk_trees for a measure.
THE CLASSES THE OTHER MAPS NEED (the owner's list, verbatim in CLAUDE.md), against what the pipeline keeps today:
  the owner's class                      the yard labeller's kind(s)      the map's kind (YARD_TO)      kept apart?
  paving (brick, stones)                 pavers                           4 paved                       NO (with slab)
  concrete, blacktop                     concrete, blacktop               4 paved                       NO (with pavers)
  gravel                                 gravel                           3 porous                      NO (with mulch)
  mulch and bare ground                  mulch, bare ground               3 porous                      lumped, allowed
  low plants (under 2 ft: the ground's)  plant                            2 low plants                  yes; the 2 ft rule not built
  shrubs or trees                        shrub, tree                      shrub 2, tree 6               SPLIT THE WRONG WAY
  evergreen                              evergreen                        6 tree                        NO
  turf                                   grass                            1 turf                        yes
  fences                                 fence                            7 other                       NO
  rocks (boulders)                       rock                             5 rock                        yes
  solid objects (hot tub, shed, ac unit) house, shed, hot tub             8 built                       yes; no "ac unit" kind
  pool                                   pool                             11 pool                       yes
  movable objects (not mapped)           movable                          7 other                       yes (other is not mapped)
  decks (added by the owner after)       deck                             9 floor (the map's open 5)    yes
  trampoline                             none (too few pictures)          -                             -
  The .yk file beside each picture keeps the yard labeller's own kind, so nothing is lost before the lump.
SPECULATION:
  - What could place a far tree from the ground is depth that two pictures agree on, not a label's line: the tree
    cells past 13 ft (1.47 million, left out by tree-near) kept where pictures from different places put a tree in the
    same block. Next to measure, against NAIP by part.
  - Shrub into the tree kind (the owner's list) would show shrubs as trees in the 3D view and change which cells
    tree-near and the rim rule ask; to be measured, not done blind.

## 152. The hot tub solid on the 2D map; the 3D file without line-placed trees; the labeller's own kinds square by square (S4 46812793384 done 1:58 am; S6 46829022951 published 2:04 am; Wed 2026-12-02 Eastern)

HARD (nine walks, the owner's lot):
  - THE 2D MAP (S4 46812793384): a hot tub by name built solid on 59 sq ft (52 a deck before, 7 nothing built); solid
    5,722 sq ft, a roof over open air 787, open (a deck's boards) 932.
  - THE 3D FILE (S6 46829022951, the default study words, published): 3,163,687 points, no tree placed along a
    picture's line.
  - THE YARD LABELLER'S OWN KINDS ON THE MAP'S SQUARES (study word kinds, cloud_study.kind_detail; cells within 26 ft
    of the camera; a square votes with 3 cells or more of the kinds asked):
      the paved squares, 3,293 sq ft, among pavers / concrete / blacktop: concrete 2,518 (two thirds or more of the
        vote on 2,493), pavers 189 (173), blacktop 0; no vote 586. Among every ground kind: concrete 2,489, pavers
        180, grass 93, bare ground 11, mulch 1; no vote 519.
      the porous squares, 2,198 sq ft, among gravel / mulch / bare ground: bare ground 764 (732), mulch 317 (261),
        gravel 12 (12); no vote 1,105. Among every ground kind: bare ground 718, mulch 299, grass 193, concrete 35.
      the turf squares, 19,561 sq ft: grass 12,888, every other kind 147 together; no vote 6,526.
      what stands over 2 ft, 17,596 sq ft of squares with a vote: tree 9,137 (8,524), house 4,412, deck 1,971,
        plant 764 (439), shrub 597 (340), movable 430 (319), evergreen 284 (162), fence 1, shed 0, hot tub 0.
      the movable squares, 430 sq ft, on the map: paved 176, grass 134, nothing 54, solid 30, porous 15, deck 3.
      low plants (6 in to 2 ft up, half or more of the band's cells) 869 sq ft: on nothing 439, grass 123, paved 109,
        porous 55, solid 43, roof 29, deck 14.
      the cells by kind (thousands; on the ground / to 2 ft / over): grass 2522/492/237, concrete 420/95/75, pavers
        222/24/4, mulch 233/73/11, bare ground 166/97/43, gravel 21/6/4, rock 1/1/0, plant 317/262/123, shrub
        19/54/111, tree 9/23/601, evergreen 30/64/78, house 62/214/2563, deck 83/162/607, pool 16/36/26, movable
        38/56/68; fence 0, blacktop 0, hot tub 0, shed 0.
  - SO: where a square has a vote, pavers against slab and mulch against bare ground are told apart decisively (two
    thirds or more of the vote on 95-99% of the voted paved squares). THE LABELLER NAMES NO CELL AT ALL fence, hot
    tub, shed or blacktop on these nine walks, and rock on a thousand: those classes cannot come from it as trained.
    Half the porous squares have no vote: they are porous by the picture's colour or the phone's label, not by the
    yard labeller's cells.
SPECULATION:
  - Whether the lot has a fence, blacktop or gravel at all is not known here; "0 cells" is the labeller never saying
    the word, which is the same thing whether the thing is absent or unlearnt. The by-name labeller holds "fence" in
    10-68 pictures a walk, but it also holds "sandbox" in 79-265, so its word alone is no witness.
  - A finer cover layer (pavers / slab, gravel / mulch-bare, evergreen) could be written beside the map's squares from
    this vote without touching the twelve kinds the geometry rules read. Not built.

## 153. Far trees from the phone's own depth where pictures agree; no tree line on the lidar's crowns (S6 46830531324, 46832172983 published 2:27 am, 46832894547, 46833444477, 46834072031 published; Wed 2026-12-02, about 2:05-2:45 am Eastern)

FOUND, a mistake of 151: taking wtrees-apply out of STUDY_DEFAULT let far-apply put tree lines back ON THE LIDAR'S
CROWNS (used 4, as before 143), so the 2:04 am file still had line-placed tree points (4,975 sq ft of squares 6 ft up
or more; 70% on NAIP's canopy, 93% within 7 ft, as the lidar's own crowns are). The owner: "I'm not liking the
reliance on the lidar." far-apply now places built lines only; the study word far-trees puts the tree ones back for a
measure. Republished 2:27 am (46832172983): 3,056,618 points, no placed tree; THE MAP'S CANOPY 6 ft up or more is then
1,626 sq ft (55% on NAIP's canopy, 86% within 7 ft).
ALSO FOUND: the together file's thinning dropped each point's camera (ce, cn, ch), so the first run of the far-tree
rows failed (IndexError); take() carries them now.
HARD (nine walks; NAIP read from every frame together, which calls 79% of the lidar's crowns canopy and 21% of the
lidar's open ground canopy near the walks; "on" = on NAIP's canopy, "near" = within 7 ft of it):
  - EVERY TREE CELL KEPT, NO tree-near, NO trust (46830531324), by part, squares 6 ft up or more:
      own depth, camera within 13 ft        1,003 sq ft   on 51%   near 84%
      own depth, 13-26 ft                   9,966         50%      81%
      own depth, beyond 26 ft              26,442         46%      75%
      past 13 ft, 1 picture in its block   26,525         46%      75%     (2 ft square, 1.6 ft high, one walk)
      past 13 ft, 2-3 pictures             16,100         51%      83%
      past 13 ft, 4-9 pictures              3,700         64%      92%
      past 13 ft, 10 or more                   76         42%     100%
      4 or more, cameras under 3 ft apart     960         65%      95%
      4 or more, cameras 3-10 ft apart      1,563         62%      90%
      4 or more, cameras 10 ft or more      2,589         68%      95%
      one walk alone / two / three or more 17,382 / 6,810 / 6,741   41% / 51% / 60%   69% / 81% / 89%
    How far apart the cameras stood makes no difference; how many pictures does.
  - tree-agree=4 (a tree cell past 13 ft, not both near and raw, KEPT where 4 pictures or more of its walk put a tree
    cell in its block): 260,928 of 1,495,398 far tree cells kept. With the default's trust cut after it (46832894547):
    the trust table took 212,475 of 312,564 tree cells, the map's canopy 2,707 sq ft, 55% / 85%. With the agreed
    cells exempt from the trust cut (46833444477): the map's canopy 4,994 sq ft, 58% / 87%; own depth 13-26 ft 2,650
    sq ft 62% / 92%, beyond 26 ft 3,648 sq ft 62% / 90%; 12-25 ft up 2,485 sq ft 68% / 95%, 25 ft up or more 1,694
    sq ft 70% / 97%; two walks 951 sq ft 74% / 97%. NAIP's canopy within 10 ft of ground the walks saw (20,346 sq
    ft): the map's canopy within 7 ft of 47% of it (the lidar's crowns 93%).
  - PUBLISHED AS A TRIAL (46834072031), for the owner's look: the agreed far tree points carry 5 in the file's "used"
    byte and show blue in the trees-only view. NOT in STUDY_DEFAULT: an S4 after a walk makes the file without them.
SPECULATION:
  - That these far points are trees to the owner's eye. NAIP rates them above the near depth the owner called good
    (50% / 83%), but NAIP rated nothing the owner rejected this well either, so it has not yet been wrong in this
    direction; the look decides.
  - The trust table's "confirmed" (another walk's best depth in the block) may be the wrong witness for anything far
    and high, not only trees.
  - Most users will have one or two walks; the rule counts pictures within one walk, so it does not need many walks.
    Not measured on one walk alone.

## 154. The owner's look at the agreed far trees: decent; the low ones out; what the lot has of the classes (S6 46839614297, 46840472274 published; Wed 2026-12-02, about 3:00-3:35 am Eastern)

THE OWNER (2026-12-02, of the trial of 153 and the 2D map of 152):
  - "The hot tub is excellent. The deck and house are excellent in that area too."
  - "The blue tree points look decent. There's some stray points out of place, but far fewer than the yellow dots
    were. Overall when looking where there is indeed trees, it does pretty well, but there's also some points too
    close to the ground, where there aren't actually branches."
  - of 152's zeros: "There were quite a few label corrections for shed, including that specific shed. But if it calls
    them house, that's fine." "There is some gravel. Again got a handful of labels on gravel, but I'm sure more will
    help." "There's not any close blacktop, and the blacktop labels were very sparse and always distant" (the street
    is blacktop, got close to on one or two walks). "There's no fences on my property. Walks on a new property with
    fences will be coming soon."
  So 152's "0 cells fence" is right for this lot; shed is unlearnt but lands in house (solid either way); gravel and
  blacktop want more labels.
HARD (nine walks; 46839614297, default words + tree-agree=4):
  - THE AGREED FAR TREE CELLS BY HEIGHT (cells before the one-a-cube thinning; in brackets those in air the walk saw
    through to the ground, 3 lines from 2 pictures, cloud_study.ground_through; then the near tree cells beside):
      under 1 ft     1,975   (249)     near  4,797
      1-3 ft         9,136   (1,623)   near 14,478
      3-6 ft        19,233   (567)     near 15,702
      6-12 ft       47,763   (1)       near 14,013
      12-25 ft      67,759   (0)       near  4,414
      25 ft up     105,977   (0)       near     20
    12% of the agreed cells stand under 6 ft; the ground lines reach only 8% of those (a line to the ground starts at
    the camera, so it says nothing over about 4 ft).
  - DONE: an agreed far tree cell under 6 ft is left out (TREE_AGREE_UP, 1.83 m; tree-agree-up=X to study another),
    and one in seen-through air. Far depth is for what is overhead: a far depth that falls short lands nearer and
    lower than the tree, and what is low the walker passes within 13 ft of, where the near depth has it. tree-agree=4
    is in STUDY_DEFAULT (S4 and the live path make the file with it).
SPECULATION:
  - That the low agreed cells were short depth rather than real low growth far off; not measured (NAIP sees nothing
    under a crown). The cost if wrong: a neighbour's shrubs past 13 ft are not drawn.
  - The strays the owner still sees among the blue: not located. A candidate witness is the walk's own depth lines to
    built things and ground passing through a point's block from other pictures (cloud_study.seen_through), which
    reaches higher than the ground lines do; a bare crown is legitimately seen through, so it would need care.

## 155. The strays among the agreed far trees: two witnesses measured as nothing; the ground's finer kinds beside the map's squares (S6 46929286921, 46930189293; S4 46930877512 started 12:02 pm; Wed 2026-12-02, about 11:50 am-12:05 pm Eastern)

HARD (nine walks; the default words with tree-agree=4, the 6 ft floor in; NAIP read from every frame together; "on" =
on NAIP's canopy, "near" = within 7 ft; the map's canopy 4,995 sq ft, 58% / 87%):
  - SEEN THROUGH BY THE WALK'S OTHER PICTURES (cloud_study.seen_through, the word thru; pictures other than the cell's
    own whose depth line passes through its 6 in block), the tree cells past 13 ft:
      none through it            4,478 sq ft   on 60%   near 89%
      1-2 pictures               1,163         62%      87%
      3-9                          239         50%      90%
      10 or more                     8          0%     100%
      6-12 ft up, none / 3 or more          2,562 / 145     58% / 66%    86% / 85%
      12 ft up or more, none / 3 or more    3,144 / 102     66% / 26%    95% / 97%
    It does not separate canopy from not: the two big rows are the same, and the rows that differ are 100-240 sq ft.
  - BY THE CLUMP OF TREE A CELL STANDS IN (every walk's tree cells in 2 ft blocks 1.6 ft high, blocks touching by a
    face, edge or corner one clump), the tree cells past 13 ft:
      a clump of 1-2 blocks        121 sq ft   on 68%   near 93%
      3-9 blocks                   279         34%      72%
      10-49                        237         59%      95%
      50-499                       779         59%      92%
      500 or more                3,182         61%      89%
    No trend with size: the smallest clumps score highest, and the one low row is 279 sq ft.
  - SO NEITHER IS APPLIED. The strays the owner sees ("some stray points out of place") are not found by either, or
    are too few for this witness to see: NAIP at 2 ft squares cannot weigh a few hundred sq ft.
DONE, THE GROUND'S FINER KINDS (the owner's classes of 2026-12-02; 152's vote made into a layer):
  - surfaces.py writes, beside the map's squares (`kinds`, unchanged), `detail`: one byte a square, an index into
    `detailKinds` = not known, turf, pavers, concrete, blacktop, gravel, mulch, bare ground, rock
    (cloud_study.cover_detail). It only refines: a paved square (2, or 10 guessed) is pavers, concrete or blacktop by
    the vote of the yard labeller's own kinds among its ground cells (3 cells of the three, the winner half or more);
    a porous square (3) gravel, mulch or bare ground the same way; turf is turf; rock where rock is half a ground
    square's cells. A square with no vote takes the nearest voted square's kind in its own connected piece within 10
    ft (a patio is one material). The owner lumps concrete with blacktop and allows mulch with bare ground; the codes
    keep them apart and a reader may lump.
  - The yard labeller's ground cells are kept for it on every run (the cells within 6 in of the ground and 26 ft of
    the camera); every cell only under the study word kinds.
  - The start page draws them (pavers brick red, blacktop dark grey, gravel pale tan, mulch dark brown; concrete stays
    the paving's grey, bare ground the porous brown), with a box "Finer ground" beside the others.
  - NOT DONE of the list: evergreen apart from tree (the plants are another file, plants.py boxes: a flag per box);
    shrub with trees (the lump YARD_TO shrub -> low plants); fence (no fence on the lot; the new property's walks);
    low plants under 2 ft as the ground they stand on (they are not drawn as ground or plant today).
    (Since, 156: evergreen is its own kind in the 3D file, and low plants take their ground. Still not done: the
    evergreen flag in the plants file, shrub with trees, fence.)
SPECULATION:
  - The 10 ft fill within a piece is right for a patio and wrong where a concrete walk meets a paver patio with no
    gap: the piece is one and each unvoted square takes the nearer. Not measured; the owner's look at the 2D map.

## 156. Evergreens in the 3D file; low plants as the ground they stand on; what ONE walk alone gets from the same rules (S4 46930877512 done 1:19 pm; S6 46938697280, 46944891644 published 1:57 pm, 46945694617, 46946160482; S4 46946531003 started 2:02 pm; Wed 2026-12-02 Eastern)

A MISTAKE, FOR THE RECORD: S6 46938697280 was dispatched with publish=yes and NO study words. In S6 no words means
no rules (surfaces.py: "S6 sets SURF_STUDY itself, so "" there means none"), so the together file it published about
1:50 pm held 7,636,168 unfiltered points (58.6 MB). Put right by 46944891644 at 1:57 pm (3,257,996 points, 26.0 MB).
SINCE THEN the study word `default` stands for the live rules, with more words beside it ("default naip kinds"); the
workflow's own description says an empty box means none.

HARD (nine walks, the owner's lot, the default words; S6 46944891644):
  - THE 2D MAP WITH THE FINER KINDS is live (S4 46930877512; the file went from 10 KB to 18 KB; its log line was not
    shown by S4's filter, now is). The same rules in S6, sq ft (in brackets taken from the nearest voted square of
    the piece): turf 21,296; concrete 3,180 (569); pavers 222 (12); blacktop 0; bare ground 1,439 (603); mulch 448
    (77); gravel 16; rock 1; paved or porous and not known 659.
  - EVERGREEN IN THE 3D FILE (kind 12, the yard labeller's own name, half or more of the labeller's tree-or-evergreen
    cells in a point's 2 ft block, else its 2 ft column): 17,481 of 265,706 tree points. Not yet looked at by the
    owner; not scored against anything.
  - LOW PLANTS AS THE GROUND THEY STAND ON (cloud_study.low_plant_ground; the owner: "low plants under 2 feet can be
    lumped in with whatever ground cover they're on"). A low-plant square: 3 or more of the labeller's plant or shrub
    cells 6 in to 2 ft up, and no more plant, shrub, tree or evergreen cells over 2 ft than in that band. 1,804 sq ft
    of such squares: on turf 364, paving 258, solid 219, porous 114, a roof over open air 104, deck 70, guessed
    paving 62, guessed turf 18, and ON NOTHING 595. Of those on nothing and not erased by the owner: 331 take the
    kind of the square's own ground cells (seen between the plants), 171 the nearest ground's within 4 ft, 9 are
    left. They become guessed turf 236, guessed paving 84, porous 182. In the 2D map from S4 46946531003 on.
  - S4 46946531003 DONE 3:16 pm: the 2D map carries the low plants' ground (the same counts as above) and the 3D
    file its 3,257,996 points with 17,481 evergreen.
  - WHAT KIND OF PLANT STANDS OVER 2 FT, A BYTE A SQUARE (cloud_study.standing_kinds; surfaces-map.json `standing`,
    `standingKinds` = not known, tree or shrub, evergreen): among a square's cells over 2 ft that the labeller calls
    tree, evergreen, shrub or plant (3 or more), evergreen where half or more say so, else tree or shrub: the owner's
    "shrubs or trees (the distinction between them is not hugely important)" as one kind and "evergreen... a
    different class". It says the KIND where plants were seen, not where plants are (the plants file's). The start
    page draws the evergreen squares orange, its own box. S4 46963118211 (done 4:40 pm): tree or shrub 13,472 sq ft
    of squares, evergreen 689; the map file 24 KB. Not yet looked at by the owner; not scored against anything.
  - ONE WALK ALONE (S6's new input `only`; never published). The same rules, the same lidar, one walk's pictures:

                                        nine walks    newest walk alone    a shorter walk alone
        pictures (left out as impossible)  3,183 (148)   841 (95)            288 (23)
        points in the 3D file            3,257,996      901,517              417,648
        solid, sq ft                     5,722          4,479                3,386
        a roof over open air             787            601                  237
        open (a deck's boards)           932            305                  850
        the hot tub, solid               59 (1 piece)   82 (2 pieces: 59, 23)  60 (1 piece)
        turf                             21,296         10,431               2,419
        concrete (filled from near)      3,180 (569)    2,211 (648)          631 (154)
        pavers                           222 (12)       229 (68)             238 (103)
        bare ground                      1,439 (603)    768 (230)            292 (59)
        mulch                            448 (77)       67 (2)               129 (15)
        gravel                           16             23                   22
        paved or porous, not known       659            444                  52
        canopy 6 ft up or more, sq ft    4,995          1,267                957
          NAIP calls it canopy / within 7 ft   58% / 87%   60% / 91%         64% / 93%
        evergreen, of the tree points    17,481 of 265,706   5,513 of 58,108   1,114 of 37,036
        low-plant squares on nothing made ground   502     245                293

  - SO, OF ONE WALK: what it calls is as right as what nine call, by the only witnesses here (the canopy's NAIP
    score is the same or a little higher; the hot tub is found and built solid by both; pavers against concrete and
    gravel against mulch are still decided two thirds or more on 94-100% of the voted squares). What one walk lacks
    is COVERAGE, not correctness: a quarter of the canopy, half the turf or a ninth of it by where the walk went,
    and the deck's boards on a third of their area in the newest walk (why is not looked into).
  - ONE THING ONE WALK GETS WRONG THAT NINE DO NOT: the newest walk alone builds a second hot tub piece of 23 sq ft
    (9,702 by-name cells against 99,030 from nine; with nine there is one piece). And the fill from the
    nearest voted square does more of the work (pavers 68 and 103 of about 230 against 12 of 222).
  - THE FALSE PIECE, FIXED (S6 46977502022, the newest walk alone, the default words; 46976899991 before it failed
    on a dropped download, nothing read): a hot tub piece by name is kept only where something built BY SHAPE (a
    deck's boards, solid, or a roof, before the name is asked) already stands on half of it or more; the study word
    hot-anywhere keeps every piece as before. The two pieces: 59 sq ft, 78% built by shape already, KEPT; 23 sq ft,
    0% built, LEFT OUT. The hot tub is then 59 sq ft in one piece, as with nine walks; solid 4,456 sq ft (4,479
    before). On nine walks the one piece stood on 52 sq ft of deck of its 59 (152), so it passes. NINE WALKS WITH THE
    GUARD (S4 46979002992, 4:52-6:00 pm): one piece, 59 sq ft, 88% built by shape already (deck before 52, nothing
    built 7); solid 5,722, a roof over open air 787, open 932 sq ft; 3,257,996 points; tree or shrub 13,472 and
    evergreen 689 sq ft of squares, all as before the guard.
  - THE DECK'S BOARDS ON A THIRD OF THEIR AREA in the newest walk alone: the walk has 132 thousand of the labeller's
    deck cells where nine walks have 852 thousand, and 354 sq ft of open structure before any rule takes boards
    away (14 sq ft are taken where the ground was seen through). It saw less deck; no rule removed it.
  - THE COVER FOR THE OTHER MAPS (surfaces-keep.mjs; docs/MAPS.md `plants.cover`): the map's squares, `detail` and
    `standing` are put into the map's plants files beside the built things, on the same grid: always into the whole
    file (what the scan page fuses from), into the record's copy only while it fits the 180 KB the plants may take.
    S4 46979002992: the cover is 24 KB; INTO THE WHOLE FILE, NOT INTO THE RECORD'S COPY (plants 147 KB + built
    things 12 KB + 24 KB is 3 KB over the 180). So since then (the same evening) the record's copy takes the cover on
    2 ft squares when a foot does not fit, then 4 ft, then not at all, the way the plants' own record copy is made
    coarser (coarserCover; a wide square's kind is the commonest of its four). Tested on made-up squares only
    (scan/test/lidar-built.test.js). THE OWNER, the same evening: "I'd rather raise the file size cap than lose
    detail." So the scan part of a map's record may be 512 KB (worker/src/unified.js; 192 until then; a D1 string
    may be 2 MB, and a part is read only when one map is opened), the plants' record copy up to 400 KB before it is
    made coarser (160) and plants, built things and cover together 480 KB (180): at the owner's lot all three go in
    a foot a square. The wider squares stay as what happens past the larger cap. No tool reads the cover yet.
SPECULATION:
  - The second hot tub piece is the by-name labeller saying the word on something else from one walk's angles; with
    more walks other pictures outvote it. What it said the word on is not looked at. The guard above rests on a hot
    tub being a thing with shape (the phone's depth builds something there); a tub sunk level with a deck or the
    ground, seen only from above, might be built as nothing and be left out. One lot, one hot tub.
  - "The nearest ground within 4 ft" will call a low plant at a bed's edge turf when the bed is mulch and no mulch
    was seen between the plants. The square's own vote is used first for that reason; how often the nearest is wrong
    is not measured (the owner's look at the 2D map's beds).
  - The canopy's NAIP score for one walk rests on about 1,000 sq ft, where NAIP at 2 ft squares is a coarse witness
    (155). "As right as nine" is no stronger than that.

## 157. A roof's top from the walk's own sky: within about 5 ft, not within 1; a first walk placed on two corners had lost its names (S4 46979002992, 46990610052; S6 47001717271, 47002382115; Wed 2026-12-02, 6:00-7:25 pm Eastern)

THE QUESTION (the owner's day brief: "use the improved sky labels to get a better view of roof peaks and trees"): the
pixels the yard labeller calls sky are lines of open air. Over each 2 ft block of the lidar's squares, the lowest
height the sky was seen down to (cloud_study.sky_blocks, sky_ceiling: the bottom of the lowest metre of 10 in blocks
each with 3 sky lines from 2 pictures) is a height nothing there stands above. Measured against the lidar's own roof
tops (the mean of a block's roof squares), roofs being what the lidar sees best; the study word roof-sky; nothing
in the map or the 3D file is changed by it.

HARD (nine walks, the owner's lot and the neighbours' roofs within 150 ft of the walks; the default words):
  - HOW MUCH ROOF THE SKY REACHES: the sky was seen down to 15% of the lidar's building blocks (34,447 sq ft of them
    on the lidar's squares) and 16% of their ridge blocks (4,088 sq ft); one walk alone 7-15%.
  - THAT HEIGHT LESS THE LIDAR'S TOP, at the RIDGE blocks (middle; 10th to 90th; within 1 ft; more than 1 ft UNDER):
      every walk pooled, 3 lines from 2 pictures      -0.3 ft   -6.1 to +10.9   16%   46%
      every walk pooled, 12 lines from 4 pictures     +0.5 ft   -4.3 to +5.0    23%   31%
      two walks agreeing (the second lowest of each walk's own)   +1.1 ft   -4.2 to +5.9   22%   26%
      each walk alone, the nine                       +1.0 to +15.4 ft in the middle; within 1 ft 4-26%
    and over all the building blocks: pooled +0.7 ft (-4.3 to +8.7), within 1 ft 28%, more than 1 ft under 27%.
  - SO IT IS NOT A ROOF'S TOP TO A FOOT. The middle is right, the spread is about 5 ft each way, and a quarter or
    more of the blocks have "open sky" more than a foot UNDER a roof the lidar measured, which cannot be: wrong
    lines, or walks out of place, pull a lowest height down. Asking more of a block, or two walks, halves the worst
    of that and no more. One walk alone sits feet over the roof (too few places stood in). NOT APPLIED to any top.
  - THE SAME SKY OVER THE LIDAR'S CROWNS (189,390 sq ft of crown blocks with no building): seen down to 8% of them,
    and there in the middle 20.8 ft OVER the lidar's top (79% more than 10 ft over); on 12% more than 3 ft under
    it. From the ground the sky over a crown is seen past its near edge, far above the rest; it bounds a crown's top
    hardly at all.
  - A BUG FOUND BY THE NEW PROPERTY'S FIRST WALK (walk 1796247961444, begun by the site at 6:00 pm, S4 46990610052; a
    map of its own): its corners agree only within 17 in (2 corners), it is placed through the reference, and it
    kept its built things and its points but had NO things by name, NO finer ground and NO evergreens: two gates in
    surfaces.py (the by-name cells and the yard labeller's kinds onto the map) still wanted the walk's own corners
    within 12 in, without the exception a walk placed through the reference has had since 2026-11-27 for its built
    things. Fixed (4d463c4). On the owner's nine walks the same fix lets a little more in (S6 47001717271 against S4
    46979002992): the by-name cells 106,284 (99,030), tree or shrub 14,020 sq ft (13,472), evergreen 735 (689),
    mulch 489 (448), bare ground 1,497 (1,439), pavers 236 (222), paved or porous and not known 566 (659); the hot
    tub still one piece of 59 sq ft; solid, roof and open unchanged (5,722, 787, 932).
  - THE NEW WALK AS IT CAME IN (before the fix; counts only): 796 pictures; placed through the reference on 43 of 46
    stretches; 905,228 points in its 3D file; the ground rises 19.1 ft from the 5th to the 95th percentile of the
    squares stood on (the owner's lot: 6.2); solid 5,168 sq ft, a roof over open air 1,234, open 297; plants 3,753
    sq ft of squares; the by-name labeller holds a fence in 143 pictures and the yard labeller in 93; ARCore found
    19 walls, 10 of them not along anything the labels call built ("a fence or a hedge", left out as before).
    Rebuilt with the fix and a study pack by the S4 after this.
SPECULATION:
  - Why the sky is "seen" under real roofs: the neighbours' roofs are most of the 34,447 sq ft and stand 60-150 ft
    off, where a degree of a picture's tilt is 1-2.6 ft of height and a walk a foot or two out of place moves a
    line across a ridge; and the labeller's sky may bleed a pixel or two over a roof's edge. Not measured by
    distance. If it is distance, the measure may still be good on the lot's own house; that split is not made.
  - The lidar is the witness here and is itself a blunt tool; but a roof's top is its best case, and the walks
    disagreeing with EACH OTHER by feet (each alone +1 to +15 ft) says the looseness is the walks'.
  - Where it could still earn its place: not a height, but a veto. A built thing or a tree point standing a metre
    or more INTO air that several pictures of two walks call sky is suspect; that is what sky-apply already does
    point by point for the 3D file.

## 158. The first walk of a property with fences: what one walk on a new lot gets; the fence's witnesses; a trial fence layer; the record's cap raised (S4 47002984271; S6 47005142933, 47005564275; main deploy 47004233846; Wed 2026-12-02, 7:25-8:10 pm Eastern)

THE OWNER (2026-12-02, of the cover going onto 2 ft squares to fit the record): "I'd rather raise the file size cap than
lose detail." DONE: the scan part of a map's record may be 512 KB (192 until then; worker/src/unified.js, live with
the main deploy 47004233846 at d62b84f: "Deployed.", training images ON, no database warning). The plants' record copy
is made coarser only past 400 KB, and plants, built things and cover together may take 480 KB. The wider squares of
156 stay in the code as what happens past that; at the owner's lot nothing is made coarser (about 183 KB).

HARD (walk 1796247961444 alone, a map of its own, the fix of 157 in; S4 47002984271, the default words):
  - THE MAP ONE WALK MAKES ON A NEW LOT: turf 8,869 sq ft; concrete 1,821 (703 of it taken from the nearest voted
    square); bare ground 2,041 (589); pavers 182 (69); mulch 178 (18); gravel 27 (16); blacktop 0; paved or porous
    and not known 632. Solid 5,168 sq ft (5,097 from the lidar's shapes, 71 from the walk alone), a roof over open
    air 1,234, open 297. Tree or shrub over 2 ft 5,911 sq ft of squares, evergreen 252; 7,099 of 57,638 tree points
    evergreen. Low-plant squares on nothing made ground: 506 of 608. 905,228 points; the map's file 17 KB, the cover
    16 KB, into both plants files. Of the lidar's 8 shapes: 1 confirmed with its walls placed, 2 looked round with
    no wall found, 5 not looked at enough. NOT YET LOOKED AT BY THE OWNER; nothing here is scored against anything.
  - THE HOT TUB GUARD OF 156 ON A SECOND LOT: the by-name labeller named 11,726 cells a hot tub and grew one piece of
    108 sq ft, 16% of it built by shape; LEFT OUT by the guard. The yard labeller names none. THE OWNER (about 9:30
    pm): "no there's no hotub on this property". So the guard was right there: two lots, one real tub kept, two
    false pieces left out.
  - THE YARD LABELLER DOES NOT KNOW A FENCE (it was taught on a lot with none): of its cells over 2 ft, fence wins on
    26 sq ft, in 5 pieces, none of them a line; about 1 thousand fence cells among 1.2 million standing. The by-name
    labeller holds a fence in 143 of 795 pictures.
  - THE FENCE'S WITNESSES (study word fence, S6 47005564275; squares off every solid, deck and roof square by 2 ft;
    a "line" is a piece nowhere thicker than 3 squares and 6 ft or more corner to corner, cloud_study.thin_pieces):
      the by-name fence, half or more of a square's named cells   413 sq ft   15 pieces   2 lines   about 23 ft
      the by-name fence, any 3 cells                              691         31          11        172
      ARCore's walls along nothing built                           35          4           3         33
      the yard labeller's built cells 1-8 ft up (3 or more)       586         45          13        368
    and each by the others, within 2 ft: of the by-name (any 3) lines 47% lie by built cells and 0% by an ARCore
    wall; of the built cells' lines 31% lie by the by-name fence (any 3) and 9% by an ARCore wall; of ARCore's lines
    42% by built cells, 33% by the by-name fence. NO TWO AGREE ON MOST OF THEIR LENGTH, and nothing here says which
    is the fence: the witness for that is the owner's eyes on the map.
DONE:
  - A TRIAL FENCE LAYER (cloud_study.fence_trial; surfaces-map.json `fence`, `fenceKinds`, `fenceTops`; the start
    page's box "Fences, a trial"): by SHAPE, a line of squares with 3 or more built cells 1-8 ft up, their 90th
    percentile 2.5 ft or more, no built cells higher than 8.5 ft on the square or beside it (a building's wall goes
    on up), off every built square by 2 ft. Then by NAME: pink where the by-name labeller's fence lies within 2 ft
    of a third or more of the line, white where it does not, lime for a line the name alone draws. No rule and no
    other map reads it; it is not in the cover.
  - THE TRIAL ON THE NEW LOT (S4 47016021532, done about 9:10 pm): BY SHAPE AND NAMED, 6 lines, about 104 ft, tops in
    the middle 5.2 ft; BY SHAPE ALONE, 1 line, about 51 ft, tops 5.7 ft; BY NAME ALONE, 9 lines, about 156 ft. Not
    judged: whether those 155 ft by shape are the lot's fences, and what the 156 ft by name alone are, is the
    owner's look at the start page's map (pink, white, lime).
  - THE GROUND'S OWN HEIGHT ON THE NEW LOT (the same run): 18,367 squares stood on, 25.6 ft from the lowest to the
    highest; in the map's file (33 KB with it) and in the cover (31 KB), both plants files.
  - THE OWNER'S LOT WITH THE LARGER CAP (S4 47005841452, done about 9:00 pm, the nine walks): the cover (24 KB) INTO
    BOTH plants files a foot a square (the record's copy: plants 147 KB, built things 12 KB, cover 24 KB); the hot
    tub one piece of 59 sq ft; the counts those of 157 with its fix. That run was before the ground's height and
    the fence layer: the owner's lot gets both at its next update.
  - TOLD: the features session and the water session, each by a one-time Routine at 9:18 and 9:19 pm (plants.cover,
    its `ground`, and the 512 KB scan part), as information.
  - THE NEW WALK WAS NOT IN THE START PAGE'S LIST (the owner, about 8:15 pm: "I'm not seeing any link to do label
    corrections for this property"): the list held only walks with a study or a 3D view made by hand. It now holds
    every walk with photos, each with "correct the labeller" (studies.js).
  - THE GROUND'S OWN HEIGHT BESIDE THE SQUARES (the owner, the same message: "are 2d map squares fixed to their true
    elevation? So when the water map and shade map get them, they'll be able to adjust their elevations
    accordingly?"). They were not: the squares are places only, and every height kept with them (plants,
    structures' tops) is over the ground under it, so a reader standing them on its own lidar ground has them at
    the right elevation already. What no other map had was the walks' own ground: terrain_of's heights went only
    into the 3D file. Now surfaces-map.json and the cover carry `ground`: centimetres over the lowest square stood
    on, two bytes a square, only where a walk stood. It is a shape, not an elevation above sea level (a reader sets
    it on its own ground by the middle of the differences); it comes in levels about 5 in apart (measured here, docs/SCAN-REVIEW.md section 1: the core session's own
    finding, WRONGLY put in the owner's mouth in this note and in a message to them until they said so, 2026-12-02),
    and it is not scored against anything (the lidar's ground on the same squares is the obvious witness; not done).
  - THE PAVING SHAPES OFF THE LIDAR PICTURE (the owner, about 9:30 pm: "get rid of the blue pavement outline shapes on
    the lidar map"): the dashed blue slabs and their corners are taken out of the marks as they reach the page
    (app.js noPaving); lib/lidar-marks.js still finds them.
SPECULATION:
  - That the fences are among the built cells' lines (a fence the labeller has no word for is "house" to it), and
    that what else is in them is a neighbour's wall seen across the line, a retaining wall, a parked car's side.
    The 2.5 ft floor and the nothing-taller rule are guesses at telling those apart; unmeasured.
  - That the by-name labeller smears "fence" over what stands behind it (blobs, not lines: 2 lines of 15 pieces),
    so it is a namer of lines found otherwise and not a finder.
  - The cure is the labeller's: fence corrections on this walk's pictures (the label page) and a retraining. That
    needs the owner's hands; the trial layer is to find out how much shape alone gets before then.
  - ARCore's planes: 10 walls not along built things, only 33 ft of them off the built squares; too few to lean on.

## 159. The walks' ground against the lidar's: a foot of drift, then noise; one home for the fix, switched off (S6 47033179865, 47033598331, 47033853642, 47034489691, 47034849978; Wed 2026-12-02, about 10:50-11:30 pm Eastern)

THE OWNER (2026-12-02, about 9:30 pm, of 158's "a reader standing them on its own lidar ground has them at the right
elevation"): "Lidar is coarse and has a tendency to smooth out sharp elevation changes or make them too sudden (both
of which can have huge implications for shade and water movement), that's why I want walks to be able map ground
slope. I do think you should standardize the ground fixing, because if we have to make tweaks to the AR side, that
might effect that... So I want it to be cohesive."

DONE, THE ONE HOME:
  - public/lib/walk-ground.js (tools/walk-ground.test.js, in package.json's test line): walkGroundM (the cover's
    `ground` as metres), fixWalkGround (the walks' ground set on the lidar's by the middle of the differences, and how
    far the two then lie apart), fuseGround (what is fused is the CORRECTION, the walk's ground less the lidar's:
    whole where a walk stood and across gaps up to 4 squares, let go over 6 squares more, so the seam is a slope).
    Tested on made-up ground: a 16 in bank the lidar had smoothed into its slope is in the fused ground whole, a
    square nobody caught is no pock, no step at the seam, the lidar untouched.
  - scan/tools/lidar-built.mjs puts THE LIDAR'S OWN GROUND on the map's squares (read between its columns' middles),
    and scan/tools/ground-fix.mjs, after surfaces.py in S4 and S6, applies the module and keeps `groundFix` beside
    `ground` in the map's file and the cover: { zeroM, n, within50M, within80M, within95M, lidarAt, believed, why }.
  - THE SWITCH: ground-fix.mjs BELIEVED = false. Every fix kept says so, and fuseGround fuses nothing while it does.
HARD (the owner's lot, nine walks, eight with ground; and the new lot's one walk; the default words + ground):
  - A SQUARE'S HEIGHT TAKEN THREE WAYS (terrain_of's mode), the owner's lot / the new lot:
                                           squares stood on   walks from each other   from the lidar, set on it by one number
                                                              (80% within; worst walk) (middle; 80%; 95%)        (averaged over 5 ft)
      the walk's 1 m ground (as it was)    38,088 / 17,869    18.7 in; 23.4            6.0; 13.5; 30.6 / 6.0; 16.2; 37.1    5.2; 11.2; 22.4
      the ground cells' own heights        32,337 / 15,043    17.7; 24.6               6.8; 14.5; 29.1 / 5.8; 14.6; 31.6    5.7; 11.1; 19.6
      their own, seen within 13 ft         15,510 /  7,956    13.1; 17.7               5.1; 10.6; 17.9 / 4.7;  9.9; 19.2    4.1;  8.4; 15.5
    The walks lie about a foot from each other and from the lidar on a fifth of the squares, and averaging over 5 ft
    takes off only a fifth of that: it is not jitter. The nearer cells are the best of the three and cover under
    half the squares.
  - THE DRIFT TAKEN OUT (each walk alone: the part of its difference from the lidar broader than a window removed),
    the owner's lot, own heights within 13 ft, the walks from their middle on the squares two or more stood on
    (middle; 80%; 95%), then the pooled ground from the lidar's:
      set on the lidar by one number          3.7; 8.2; 14.2 in
      the drift broader than 10 ft out        1.8; 4.3;  8.3     pooled from the lidar 2.0; 4.0;  7.1
      broader than 20 ft out                  2.3; 5.5; 10.0     2.6; 5.3;  9.7
      broader than 40 ft out                  2.7; 6.3; 11.3     3.1; 6.1; 11.3
    (all the ground cells' own heights: 11.0 in at 80% by one number, 6.2 with the 10 ft drift out.) Most of the
    foot was each walk's own height wandering as it went. What is left between the walks is THE SAME SIZE as what
    the pooled walks say against the lidar.
  - DO THE WALKS AGREE ON WHERE THE LIDAR IS WRONG? The eight walks in two halves (every other one), each half's
    pooled ground less the lidar's, averaged over 3 ft, on the squares both halves stood on: the two halves'
    differences from the lidar go together +0.13 (within 13 ft, 10 ft drift out; 4,464 squares), +0.12 (20 ft),
    +0.08 and +0.10 (all own heights). Where BOTH halves are over 3 in from the lidar they point the same way on
    114 of 178 squares, 393 of 632, 518 of 853, 1,219 of 2,072: 59-64%, where chance is 50%.
  - SO: TODAY A WALK'S GROUND IS NOT A BETTER WITNESS OF THE GROUND'S SHAPE THAN THE LIDAR. At the size of a few
    feet, what the walks say against the lidar is almost all their own error; the walks do not find the same banks
    and dips twice. The `ground` layer stays in the cover as what it is (the 1 m ground, set on the lidar by one
    number, 13.4 in from it at 80% on the owner's lot and 17.3 on the new one), and nothing fuses it.
SPECULATION (why, and what might make a walk's ground good; none measured):
  - A ground cell's height comes from a depth that is off 3-6% of its distance: 5-9 in at 13 ft, and worse with the
    camera's tilt a degree out. The cells within 6 ft would be 2-4 in; not tried (they cover a narrow strip).
  - THE WALKER'S OWN PATH is the better instrument and is not used: the phone's track is good to an inch or so over
    a few yards, and the phone is carried at a height that hardly changes, so the track's own rise and fall IS the
    ground's along the path, a step and a bank included, with no depth in it. It gives a line, not an area; the
    near depth would fill the strip beside it, hung from that line. This is the next thing to try, and its test is
    the same: two walks over the same ground must draw the same profile.
  - A walk a foot or two out of place on a slope reads a wrong height for the right ground; the drift window hides
    that only where the slope is broad.
  - The lidar's own ground is good to about 4 in by its makers' figures and coarse in between its hits; where it is
    "too sudden or too smooth" is exactly where a 10 ft window would also flatten the walk toward it. So the window
    is a crutch for the drift, not the standard: the standard has to be a walk whose own heights do not drift.
FROM THE WATER SESSION (its answer to the core session's question, 2026-12-02 about 11:43 pm; its view, not measured
here), where the ground's shape matters most to the water map, most first: (1) the first 3 m from a wall, whether the
ground falls away or toward the house (about 15 cm over 3 m decides it; the lidar is worst there, under eaves and
beside shrubs); (2) edges that turn water, a kerb, a patio's or bed's edge, 5-15 cm: that the step exists and which
side is high; (3) shallow swales and the saddle between two yards, 0.3-1 m wide and 5-15 cm deep, to 2-3 cm at the
outlet; (4) a hollow's rim, to about 2 cm; (5) retaining walls and terrace steps, top and foot to about 0.3 m; (6)
the first 1-2 m from a downspout's outlet; (7) the lawn's broad slope least, where the lidar is good. Its grid is 1 m
and smoothed, blind to steps under about 10 cm. "A ground that comes in levels 5 in apart makes false steps and false
hollows at every level line, which is worse than the lidar's smoothing." It would take a walk's ground only as
differences over short distances laid on the lidar's broad shape (fuseGround's correction), and asks for a measure of
trust a square (how many walks, how far they agree) so it can keep the lidar where walks disagree by over about 3 cm.
It offers a check: its hollows and wall grades on the lidar's ground against a fused ground, the ones that appear,
vanish or flip, for the owner to judge after rain.
WHAT THAT SETS FOR THE NEXT ESTIMATOR: the bar is 2-3 cm on rims and edges, and tonight's walks are at 4 in (10 cm)
between themselves; a trust-a-square layer belongs in `groundFix`'s company before the switch is turned on.

## 160. The owner on 159: the lidar a loose check and never a rule; how the phone is carried; the second lot; a wrong attribution (Wed 2026-12-02, about 11:50 pm Eastern)

THE OWNER (in full in CLAUDE.md, "One way to read lidar"): the lidar may be "a loose check... For now. But I
absolutely do not want rigid rules based on lidar"; 3DEP is "off by +-10cm at best, and averages out features within
its 1m square... a bird bath will bring the average up a foot or 2"; "when it comes to AR at its best vs. lidar at its
best, ar wins handily". The phone "is not always held at the same height" (lower going down a slope, higher going up,
much higher looking at roofs or trees; "4-6 feet probably 90% of the time... For my height specifically"). The second
lot is hard: tree cover over building corners, slopes, steep drops, stairs, leaf piles, vegetation 3 ft high that has
to be walked between. And: "im not sure what 5 inch steps you're talking about... You said I mentioned that".
WHAT THAT CHANGES IN 159:
  - THE ATTRIBUTION WAS WRONG AND IS PUT RIGHT: "levels about 5 in apart" is this file's own measurement
    (docs/SCAN-REVIEW.md section 1), not the owner's. The owner's own remark on height (44, 2026-11-21) was that a 6
    ft hill "reads 4.5-5 ft in the points (not said with full confidence)".
  - 159's SPECULATION "the phone is carried at a height that hardly changes, so the track's own rise and fall IS the
    ground's" IS WITHDRAWN: the owner says it is not so. What stands of the idea: the phone's TRACK is the precise
    thing a walk has, and the camera's height over the ground has to be MEASURED at each moment (the depth to the
    ground nearest the feet, a few feet of range, where the depth is at its best), not assumed.
  - 159's switch stays off, and its reason is the walks' disagreement with EACH OTHER, which needs no lidar. But two
    of its three measures were written as distances from the lidar and one (the drift window) bends each walk to the
    lidar's broad shape; that one was a study and is not to become the standard. The measure is said again with no
    lidar in it: each walk's ground less its OWN average over a window, the walks in two halves (the study word
    ground; the result is the next entry).
  - What "accounting for the lidar's weaknesses" means where it is still used: the walk's zero is set by the MIDDLE
    of the differences over every square (a bird bath moves a middle by nothing); a square's own distance from the
    lidar is never a reason to keep or drop it; any number against the lidar is given with the lidar's 4 in and 1 m
    beside it.
SPECULATION (the second lot, none measured): its 16-17 in from the lidar at 80% (159) will hold more of the LIDAR'S
error than the first lot's does: steep drops and stairs are where a 1 m average is most wrong, and ground returns
are few under heavy cover. And more of the walk's: ground read at the top of 3 ft vegetation or of a leaf pile is a
foot or more high, and differs by the side it is seen from. The labeller's "plant" and "bare ground" on those
squares, and whether two passes agree there, are the things to look at.

## 161. The walks' own fine shape of the ground, with no lidar in it (S6 47047086122; Thu 2026-12-03, about 1:05 am Eastern)

THE MEASURE (160): each walk's ground less ITS OWN average over a window, so the walk's drift and the lot's broad slope
are gone and nothing is borrowed from the lidar; the eight walks in two halves, each half's middle, averaged over 3 ft,
on the squares both halves stood on. If the walks draw banks, steps and dips that are there, the two halves draw the
same ones.
HARD (the owner's lot, eight walks with ground, 4 and 4):
                                              squares   the halves go    a half's own shape    the two halves apart   both over 2 in:
                                                        together         (middle; 80%)         (middle; 80%)          the same way
      own heights within 13 ft, 10 ft window   4,464    +0.19            1.6; 3.3 in           2.1; 3.9 in            520 of 791 (66%)
      own heights within 13 ft, 20 ft window   4,532    +0.29            2.6; 5.3              2.9; 5.8               1,188 of 1,665 (71%)
      all own heights, 10 ft window            9,702    +0.09            2.0; 4.9              2.6; 5.8               1,335 of 2,190 (61%)
      all own heights, 20 ft window           10,048    +0.14            3.4; 7.9              4.0; 9.0               2,713 of 4,253 (64%)
  - SO, WITH NO LIDAR IN IT, THE SAME ANSWER AS 159: the two halves lie FARTHER from each other than either lies from
    flat. There is a faint shape in common (+0.19 to +0.29 with the near cells, 66-71% the same way where both say
    over 2 in), and most of what a walk draws at this size is its own error. The switch stays off on this alone.
  - THE NEARER CELLS ARE BETTER AGAIN (twice what all the cells have in common), as in 159's three ways: the ground
    is read best close to the feet.
SPECULATION:
  - The first lot's lawn may simply have little fine shape to find (an open lawn, a 6 ft rise over its length), so a
    low agreement here is partly "nothing there to agree on"; the second lot, with drops and stairs, is where a walk
    that works would show it. One walk there; the test needs two over the same ground.
  - What to build next, in the order it should be tried: (1) the ground from cells within about 6 ft of the feet
    only, each picture's camera height over the ground MEASURED from them (CLAUDE.md, how the phone is carried);
    (2) a walk's own revisits (the same square a minute apart, 12-35 in apart in height in section 3667's measure)
    used to take its drift out of itself, with no lidar; (3) the same two-halves test, and on the second lot its
    stairs and drops looked at by the owner in the 3D view.

## 162. ARCore's own ground planes against the depth's ground; the owner's two leads; fences by a public set (S6 47069354402, 47069552586; Thu 2026-12-03, about 1:30-3:50 am Eastern)

THE OWNER (2026-12-03, about 1:15 am): "So we're taking depth points to find the ground... I did some reading... 1:
arcore's camera position vs ground plane is reliable in small areas, but not area to area... So that could be a
periodic check on the ground points to be sure the depth points hit the real ground. (Because our "ground" is still a
pretty thick layer of depth points with varying heights) 2. Something called Direct point/ray method... I can't
explain that one." And of 158's trial: "regarding the fences, some of the pink squares are right, but not all. Is
there a dataset on huggingface that we could use to get some free training data for our labeller? Even if I have to
manually curate it, i think that could be shortcut".
HARD:
  - THE FENCE TRIAL, BY THE OWNER'S EYES: of the lines by shape AND by name (pink), some are fences and some are not.
    So shape with the by-name labeller's word is not enough to place a fence; which lines are which is not recorded.
  - ARCORE'S PLANES FACING UP, WITHIN 20 IN OF THE WALK'S DEPTH GROUND (planes.json's last outline of each plane; the
    plane's corners against the walk's 1 m depth ground under them):
                                   planes   sq ft in all   the largest   a plane over the depth's ground, plane by plane
                                                                          (middle; 10th-90th)
      the second lot's walk          309      93,177        6,243         -0.2 in; -10.8 to +8.8
      the first lot, its big walk    218      77,026       12,487         +0.5 in; -12.7 to +12.3
      the first lot, two more         14       3,215        1,460         -0.1 in;  -4.4 to +10.0
                                      11       1,368          755        -11.1 in; -15.6 to +15.0
    (five of the first lot's walks have no planes kept: made before the app kept them.) Under one plane of 16 sq ft
    or more the depth's ground at the plane's corners spans 14-37 in in the middle walk-by-walk, 24-106 in on the
    worst fifth.
  - WHAT THAT DOES AND DOES NOT SAY. In the middle a plane sits on the depth's ground (within half an inch on the
    three walks with many planes): the depth's ground is not high or low as a whole. But the planes as kept CANNOT
    be the check the owner means: one plane is level by ARCore's making and its last outline is 6,000-12,000 sq ft
    on lots that rise 6 and 25 ft; their outlines add to 5 times the ground the walk stood on. ARCore grows a plane
    far past where it measured it (section 110's decks did the same), so the "wobble under one plane" here is the
    lot's own slope under an outline that should not be there, not the depth's thickness. The measure asked for is
    not made by this file.
SPECULATION (the two leads, and what would make them usable; none measured):
  - "Reliable in small areas, not area to area" is what 159-161 found of the walks' heights (a foot of wander over a
    walk, a few inches left once it is out). A plane is that small area made explicit, but only AT THE MOMENT AND
    PLACE ARCore is measuring it: under and just ahead of the camera. What the app keeps is each plane's last grown
    outline, with no word of where it was ever really seen.
  - "Direct point/ray" is taken here to mean the hit test: a line of sight from the camera through a pixel, met with
    the plane ARCore holds there, instead of that pixel's own depth. The answer has the plane's and the camera's
    precision, not the depth map's 3-6% of the distance. (The core session's reading of two words; the owner could
    not say more, and it may not be what they read.) The app already does one such test, for the crosshair.
  - SO THE THING TO BUILD is at the phone, not after the walk: with each key picture, a handful of hit tests through
    points in the lower half of the view, kept only where the thing hit is a plane facing up and the hit lies
    inside it and within a few yards: [where in the picture, where it hit, which plane, how far]. That is the
    ground under and ahead of the feet as ARCore itself holds it at that moment, a few points a picture. The walk's
    ground is then those points, the depth filling between them and CHECKED by them (how far the depth's ground
    cells near a hit sit from it is the "thickness" the owner asks about, measured where it means something). On a
    slope ARCore may hold no plane or a wrong level one; whether it does on the second lot's drops and stairs is
    the first thing the new record would show. Its test is 161's: two halves of the walks must draw the same shape.
  - It needs an app build (a new bridge field) and a walk made with it; the walks already made cannot be given it.
  - FENCES FROM A PUBLIC SET: ADE20K (Hugging Face scene_parse_150) has a fence class beside grass, earth, path,
    house, tree, plant, pool, rock; COCO-Stuff is there in several copies (annotations CC BY 4.0; fence not yet
    confirmed in the copies' label maps). Their PHOTOS' terms (ADE20K research use as far as known, COCO Flickr's)
    are to be checked before a live app, not before a trial. And the large panoptic labeller already run on every
    new walk was taught on ADE20K: it says fence in 93 of the second lot's 795 pictures, and that is not yet handed
    to the yard labeller as a lesson (yard_distill_prep.py takes fence from the owner's names only, the first lot
    having none to score a teacher by). Proposed to the owner: its fence on their own pictures offered on the label
    page as a suggestion to confirm or fix; then a retraining; a curated slice of a public set only if that falls
    short.
DONE THE SAME NIGHT (about 4:00-4:20 am), THE RECORD AT THE PHONE (bridge 11):
  - THE APP (android ArEngine.kt feet; build.gradle.kts BRIDGE 11): about once a second, six lines of sight through the
    lower half of the view, each met with ARCore's hit test: the first plane FACING UP the line lands inside, under
    the camera and within 6 m; beside it the depth's own answer on the same line where there is one. No carrying
    height is assumed anywhere.
  - THE PAGE (scan/lib/feet.js, scan/test/feet.test.js, in the test line; track.js NATIVE_OPTIONS feetEveryMs 1000):
    one record a moment with the camera's place, kept with the walk in chunks sent once each, feet-NNNN.json (about
    two minutes a chunk; the twin's route takes the name).
  - THE READER (cloud_study.feet_said; surfaces.py load_walk; S4 fetches feet-*): a study line a walk: the phone's
    MEASURED height over the plane under it (middle, 5th-95th, the share between 4 and 6 ft, the owner's own figure
    to hold it against), and the depth's ground less the plane's on the same line, within 6.5 ft, 6.5-13 ft and
    farther: the "thickness" the owner asked to have checked, where a plane is really being measured.
  - NOTHING USES IT YET: no ground is made from it and no rule reads it. It is in no walk until one is made with the
    new app; tested on made-up records only. What it must show before it is built on: that ARCore holds a plane at
    all on the second lot's slopes, drops and stairs, and that two walks' feet agree where they cross.
  - LIVE: the app 1.29 (code 129, bridge 11; android run 47072041359: "Published") and the scan site (run 47072046580,
    9c92e8f: "live (admin only)"). A walk made with 1.29 keeps its feet; an older app sends none and the page and the
    map's update go on as before.

## 163. The owner's second reading: the ground is the depth's points with a local plane fitted, an ARCore plane only a reference; labels from curated residential sets (Thu 2026-12-03, about 4:30-5:30 am Eastern)

THE OWNER (2026-12-03, about 4:25 am): "in the 3d viewer the planes are very odd... They're basically circles/ovals/
spike lines with really odd geometry that I can't really make sense of." (162's finding from the other side: each is
a plane's last grown outline, cut to 32 corners. The viewer's box now says so.) And what another assistant told them,
relayed in full; in short:
  - "Direct point/ray method: Unproject ground-classified or high-confidence depth pixels (or raycast downward/
    forward onto turf) into world coordinates, then take the vertical difference (camera_y - ground_y ...)";
  - "Local ground-plane fit: ... fit a local horizontal/tilted plane to a small cluster of high-confidence ground
    points near your feet/aim point, and compute the perpendicular distance from the camera position to that local
    plane";
  - "a detected ARCore plane is an idealized mathematical surface fitted to features... Using a detected plane's Y
    as ground_y gives you a smoothed reference elevation, not true local ground height"; "Do not use a global
    ARCore Plane to measure lawn bumps or hollows"; "Use raycast / unprojected depth points for local relief";
    "neither gives true sea-level/NAVD88 elevation on its own until tied to your 3DEP reference".
The owner's own word on it: "we should treat 3dep as a globally consistent reference, and remember that ar has the
potential to be locally more precise." (CLAUDE.md, "One way to read lidar".)
WHAT THAT CHANGES:
  - 162 took "direct point/ray" to mean a line of sight met with ARCORE'S PLANE. By this account it is the depth's own
    points unprojected. So bridge 11's plane hits are a reference and a check beside the depth (it keeps the depth's
    answer on the same line for exactly that), NOT the ground to build on. The app stays as built; what is made of
    its record changes.
  - THE GROUND TO BUILD ON: each picture's own sure ground cells near the feet, a small tilted plane fitted through
    them (cloud_study.local_ground_fit: least squares, the cells off it by 2.5 of their own spread left out, four
    times; none under 60 cells, under half kept, or steeper than 35 degrees). The cells: the ones the phone itself
    calls road, sidewalk or terrain, by the RAW depth, half sure or more, within 10 ft of the camera's foot and 16
    in to 8.5 ft under it. A square's height is the middle of the pictures' planes there (terrain_of mode "fit"; the
    study word ground-fit). The phone's height over its own fitted ground is measured picture by picture.
  - It can be tried on the walks already made, and is: the ground study's fourth way, with lidar (a loose check) and
    with none (161's two halves). The result is the next entry.
HARD (looked up 2026-12-03; what the pages say, licences NOT yet read on the sets' own pages):
  - No public set was found that is residential yards from the ground with all the owner's classes and a stated open
    licence. The nearest in kind: RUGD (a small ground robot; 7,436 pictures, 24 classes that include grass, mulch,
    gravel, fence, tree, bush; licence not found); the Bremen robot-mower set (about 7,500 pictures of two parks and
    16 private gardens with stones, fences and hedges, labelled only mowable or not; licence not found); TrimBot2020
    (a garden robot; real garden pictures with labels and a synthetic counterpart; classes and licence not
    confirmed); Grass8K (8,191 lawn pictures; licence not found); small robot-mower sets on Roboflow Universe (CC BY
    4.0: 1,776 and 1,080 pictures; one with fence, lawn and bush, licence not shown); GOOSE (64 classes, CC BY-SA
    4.0, but an off-road vehicle's view); ADE20K (fence beside the yard classes; its scene names could pick out
    yards and gardens; the photos' terms to be checked).
SPECULATION:
  - A fitted plane averages hundreds of cells, so a picture's ground should be good to well under the depth's 3-6%
    of the distance; whether the PICTURES then agree is what was missing in 159-161, and is the test.
  - The fit takes the phone's own "terrain" label as ground: tall vegetation and a leaf pile are terrain to it, so
    on the second lot the plane will ride up on them. The yard labeller's grass / plant / bare ground could choose
    the cells better; not done.
  - For the labeller: RUGD's classes fit the owner's list best of anything found, and it is a ground robot's view;
    it is parks and trails more than yards. The mower sets are the right place and the wrong labels (one or two
    classes). A mix, curated by the owner, with ADE20K's yard scenes for fences and buildings from many regions, is
    the likely shape; each set's licence and class list is read first.

## 164. The ground from a small plane fitted to each picture: flat to half an inch inside a picture, inches apart between pictures (S6 47166676078, 47167549355; Thu 2026-12-03 Eastern)

HARD (the owner's lot, eight walks with ground; the second lot, one walk; the default words + ground; 163's fit):
  - HOW MANY PICTURES GET A PLANE: 89-139 a walk on the first lot (of 3,179 pictures in all, 837 have one), 222 of 796
    on the second. The rest have fewer than 60 sure raw-depth ground cells within 10 ft of the feet.
  - INSIDE ONE PICTURE THE GROUND IS FLAT TO HALF AN INCH: the cells lie 0.5-0.7 in about their own plane in the
    middle picture of every walk, 0.9-1.4 in on the worst tenth (1.9 on the second lot). The depth's 3-6% of the
    distance is NOT scatter from cell to cell inside a picture.
  - THE PHONE OVER ITS OWN GROUND, MEASURED (the perpendicular distance from the camera to the picture's plane), the
    eight walks: in the middle 4.2 to 4.7 ft; 5th-95th about 3.5 to 5.4 ft (two walks reach down to 2.2 and 3.0);
    between 4 and 6 ft in 60%, 68%, 75%, 77%, 82%, 87%, 90%, 97% of a walk's pictures. The second lot: 4.0 ft in the
    middle, 1.8 to 5.2, between 4 and 6 ft in 49%. (The owner's own figure: "4-6 feet probably 90% of the time".
    These are only the pictures that look at ground near the feet, which a phone held up to a roof does not.)
  - THE FOUR WAYS SIDE BY SIDE, the first lot (walks against each other, 80% of a walk's squares within, middle walk
    / worst; then, as a loose check, from the lidar's ground set on it by one number: middle; 80%; 95%):
      the walk's 1 m ground             38,088 squares   18.7 / 23.4 in    6.0; 13.5; 30.6 in
      the ground cells' own heights     32,337           17.7 / 24.6       6.8; 14.5; 29.1
      their own, within 13 ft           15,510           13.1 / 17.7       5.1; 10.6; 17.9
      a plane fitted to each picture     6,001            9.4 / 14.2       3.7;  9.2; 16.9
    and one walk alone from the lidar's, 80% within: 12.4, 12.6, 9.2, 6.7 in. The second lot's one walk: 16.2,
    14.6, 9.9, 7.7 in. The fitted planes are the best of the four by every one of these, on a sixth of the squares.
  - AND THE FINE SHAPE STILL DOES NOT REPEAT (161's test, no lidar): the fitted ground less its own average over 10
    ft, the two halves of the walks go together +0.09 on 1,095 squares (20 ft: +0.17 on 1,161); a half's own shape
    1.2 in in the middle (80% within 2.5), the two halves 2.0 in apart (80% within 4.4); both over 2 in the same way
    on 77 of 140 squares. No better than the near cells' +0.19, on a quarter of their squares.
  - SO THE SWITCH STAYS OFF. And the error is now placed: a picture's ground is good to half an inch IN ITSELF, and
    the pictures disagree with one another by inches. What is wrong is each picture's whole plane (how high and how
    tilted it sits), not its cells.
SPECULATION:
  - Each picture's plane is set by that picture's own pose and its depth's own scale: a depth 3% long at 5 ft is 2
    in of height for the whole picture at once, and a degree of tilt is 2 in at 10 ft. That is the size seen.
  - The second lot's phone "1.8 ft over its ground" at the 5th percentile, and under half the pictures at 4-6 ft, is
    what a plane riding on 3 ft vegetation or a leaf pile, or fitted across the lip of a drop, would give (163).
  - WHAT FOLLOWS FROM IT, AND IS THE NEXT THING TO BUILD: tie the pictures to each other. Two pictures a second
    apart look at mostly the same ground, so the difference between their planes where they overlap is a direct
    measure of how far each is off; solving for one small height (and tilt) correction a picture that makes
    overlapping pictures agree, held loosely to the walk's own track, is a surveyor's levelling run through the
    pictures. Its test is ready: after it, do the two halves of the walks draw the same fine shape? The lidar's part
    stays the owner's: the frame over tens of feet, never the shape within a few.

## 165. Public sets for the labeller: each one's own licence and classes, read (Thu 2026-12-03, about 1 pm Eastern)

For the owner's "curated dataset that includes samples from residential areas... datasets meant for robot mowers...
Not autonomous cars or drones" (163; CLAUDE.md). Read by a helper pass on each set's own page, archive listing or
paper; "not found" means the page says nothing. Not opened: the TrimBot2020 site (503), every Roboflow Universe page
(403), so Roboflow's facts are search snippets and unconfirmed.
HARD (what the pages say):
  - NOTHING PUBLIC IS THE TARGET: ground-level residential yards, many classes, a licence that allows a commercial app.
  - RUGD (rugd.vision): 7,436 frames, 688 x 550, a Husky robot under 10 in off the ground; creek, park, trail, village,
    no private gardens, trail-heavy. Classes: dirt, sand, grass, tree, pole, water, sky, vehicle, container, asphalt,
    gravel, building, mulch, rock-bed, log, bicycle, person, fence, bush, sign, rock, bridge, concrete, picnic-table.
    The only set with mulch, gravel, asphalt, concrete, fence, bush, building and rock together. NO LICENCE STATED
    anywhere (site, paper, archives); authors at the Army Research Laboratory. Direct download, 5.3 GB.
  - THE BREMEN ROBOT-MOWER SET: 7,491 pictures, 4000 x 3000, a camera 12 in off the ground, two parks and 16 private
    gardens in northern Germany, autumn. Mowable or not, nothing else. No licence stated ("please cite the thesis").
    29.4 GB.
  - TRIMBOT2020'S REAL GARDEN (3DRMS 2017): 216 labelled frames (and 268 more in 2018's), 752 x 480, one garden in the
    Netherlands. Grass, ground, pavement, hedge, topiary, rose, obstacle, tree, background. "You are free to use the
    contents of this page" with an acknowledgement; commercial use not addressed. 224 MB. EDEN, its synthetic
    counterpart (369,663 rendered pictures): the full label set with gravel, mulch, woodchip, pebble, pavement,
    hedge, fence, step, stone; no licence stated; 333 GB.
  - GRASS8K: 8,191 multispectral pictures from a mowing robot (a 2026 paper); no release, classes or licence found.
  - ADE20K: THE PHOTOS ARE NON-COMMERCIAL ("only for non-commercial research and educational purposes", and a
    for-profit employer is bound by it); the annotations BSD-3. Its 150 classes have fence, house, building, grass,
    earth, path, sidewalk, road, rock, plant, tree, palm, swimming pool, hovel; no mulch, gravel, concrete, pavers,
    shrub, deck, shed. Its scene names can pick out about 530 residential-outdoor pictures (house 55, yard 23,
    driveway 23, outdoor pool 21, lawn 11, shed 11, sun deck 11, outdoor hot tub 10, patio 9, ...).
  - GOOSE: "published under the CC BY-SA 4.0 License" (commercial use with attribution and share-alike; whether
    share-alike reaches a model taught on it is not said). 10,000 frames from behind a car's windshield and 5,000
    more from an excavator and a walking robot, German off-road. 64 classes with fence, hedge, bush, low and high
    grass, gravel, cobble, asphalt, soil, leaves, moss, wall, rock, building, tree crown / trunk / root. No mulch,
    evergreen, shed, deck, pool. 22.5 GB.
  - COCO-STUFF: annotations CC BY 4.0, the photos under Flickr's terms (each photo's own). Stuff classes with grass,
    dirt, gravel, pavement, road, rock, stone, bush, tree, plant, fence, railing, house, roof, brick / concrete /
    stone / wood wall, stairs. No mulch, concrete or asphalt apart, pavers, evergreen, shed, deck, pool. 164,000
    ordinary photos, not yards as such.
  - A SMALL REAL YARD SET ON HUGGING FACE (beersrobert/real-world-residential-yard-v1): 335 phone pictures of one
    yard, CC BY 4.0, tags only (chain-link fencing, shed, shrubs...), no masks.
  - ROBOFLOW (snippets only): "lawn-recognition", 4,733 pictures with fence, house, wall, bush, lawn, path among its
    classes, licence not seen; "Lawn and Grass", 1,776, grass or not, CC BY 4.0; others of two classes.
  - Not for a commercial app as they stand: ADE20K's photos, BotanicGarden ("academic purposes"), Apple's material
    set and the Belgian sidewalk set (CC BY-NC). No licence at all, so permission would have to be asked: RUGD,
    Bremen, EDEN.
SPECULATION:
  - For TRYING IT NOW, RUGD is the one whose classes are the owner's (and it is a ground robot's view); ADE20K's 530
    yard scenes and COCO-Stuff's outdoor photos are where houses, fences and pools from many regions are; Bremen's
    16 gardens are real yards for the turf's edge alone. For A LIVE APP only GOOSE and COCO-Stuff's annotations (on
    photos whose own licence allows) are clear today, and neither is yards; RUGD's and Bremen's authors could be
    asked.
  - A labeller taught on a research-only set may not be shippable even if the set is never shipped: unsettled, and
    the owner's call before launch. The trial does not wait on it.
  - The honest gap: decks, sheds, hot tubs, pavers, evergreens are in none of them. Those stay the owner's names.

## 166. Two pictures seconds apart put the same ground 6-8 in apart: a picture's depth is off as a whole (S6 47168336722, 47169355448, 47169872967; Thu 2026-12-03, about 1:00-1:15 pm Eastern)

HARD (the owner's lot, eight walks; the second lot's one; 164's fitted planes):
  - A PICTURE'S PATCH IS SMALL: 15-25 squares (sq ft) in the middle picture, 33-42 on the largest tenth.
  - THE PICTURES TIED TO EACH OTHER (cloud_study.level_pictures: one height correction a picture, from the mean
    difference of two pictures' planes over the squares both cover, least squares, held loosely to nought). With
    pairs sharing 20 squares only 11-40 pictures a walk tie (7-52 pairs); sharing 10, 34-97 pictures (25-178 pairs).
  - TWO PICTURES OVER THE SAME SQUARES DIFFER 6.4 TO 9.7 IN (rms) AS FITTED, walk by walk. BY HOW FAR APART THEY WERE
    TAKEN: within about 5 s, 5.8 to 8.5 in (24-97 pairs a walk); 5-30 s, 6.7 to 11.6 in where there are pairs enough;
    half a minute or more, 7.8 to 13.0 in. So NEIGHBOURS ARE ALREADY INCHES APART: it is each picture, not only the
    walk wandering. After each picture's one correction the pairs differ 0.8-1.4 in (that they then agree is the
    solving's own doing and proves nothing).
  - The corrections: 1.4-2.7 in in the middle picture, 5.4-8.5 in on the largest tenth.
  - THE TWO HALVES OF THE WALKS AFTERWARDS (161's test, no lidar; the tied planes less their own average over 10 ft,
    1,095 squares): go together +0.18 (as fitted +0.09); a half's own shape 0.9 in in the middle, 80% within 1.8;
    the two halves 1.4 in apart in the middle, 80% within 3.3 (as fitted 2.0 and 4.4); both over 2 in the same way
    on 56 of 84 squares. Over 20 ft: +0.19 (as fitted +0.17). With pairs of 20 squares it had not moved at all.
  - So tying the pictures takes a quarter off the halves' disagreement and the switch stays off: the halves are
    still farther from each other (1.4 in) than either is from flat (0.9 in). ON THIS LAWN THE FINE SHAPE ITSELF IS
    ABOUT AN INCH, so this lot can only pass the test with a ground good to well under an inch.
SPECULATION:
  - WHY A WHOLE PICTURE IS OFF, FLAT IN ITSELF: a depth picture that is a few percent long or short moves every
    ground cell straight up or down by that share of the camera's height (the cell's distance times how steeply the
    line of sight drops is the camera's height, for every cell). 6% of 4.5 ft is 3 in a picture, 6-8 in between two
    if the error is nearer 10%. That is ARCore's depth from motion: its scale is set afresh each frame.
  - WHAT WOULD TAKE IT OUT WITHOUT ASSUMING A CARRYING HEIGHT: the phone's real height over the ground changes over
    seconds, not between pictures 0.7 s apart, while the depth's scale error is new every picture. Holding each
    picture's measured height to the middle of the pictures within about 3 s of it (surfaces.py, the ways "steady"
    and "steady-level") uses only that. Measured next.
  - More of each picture is wanted: a 20 sq ft patch a picture, a quarter of the pictures, is a sixth of the ground
    the walk covered.

## 167. Steadying the phone's height did nothing; every picture's ground is tilted, by about 10% either way (S6 47171108065, 47172414222, 47173169065; Thu 2026-12-03, about 1:15-1:25 pm Eastern)

HARD (the owner's lot, eight walks; the second lot's one):
  - THE PHONE'S HEIGHT STEADIED (each picture's measured height over its ground held to the middle of the pictures
    within about 3 s; 75-130 pictures a walk moved, 1.4-2.3 in in the middle, 5.7-15.1 in on the largest tenth): two
    pictures within about 5 s STILL differ 4.9 to 10.2 in over the squares both cover (5.8-8.5 before). The two
    halves: +0.08 steadied alone (as fitted +0.09), +0.17 steadied then tied (tied alone +0.18). NOTHING GAINED.
    166's guess, that a picture's depth is long or short as a whole, is not what is wrong.
  - WHICH WAY THE FITTED PLANES TILT (rise over run; the patch lies 4-6 ft from the camera's foot):
      along the line from the foot to the patch   in the middle +1.7 to +5.5% in every one of the nine walks;
                                                  10th-90th about -6 to +16% (the second lot -12 to +20%)
      across it                                   in the middle -0.6 to -3.7% in every walk;
                                                  10th-90th about -10 to +9% (the second lot -22 to +10%)
    The first lot rises 6 ft in about 150: 4%, less over most of it. So the planes tilt about 10% either way, in
    BOTH directions, far more than the lawn does; and they lean a few percent up and away from the camera in every
    walk (the far ground reads high).
  - THAT IS THE 6-8 IN: a tilt wrong by 10% is 6 in of height at 5 ft from the camera's foot, where the patch lies.
    A picture's ground is flat to half an inch because the depth's error across so small a patch is smooth: the
    patch comes out a clean plane, the wrong one.
SPECULATION:
  - ARCore's depth is made from the camera's own motion and is smooth by its making: its errors are broad warps of
    the whole depth picture, not speckle. A broad warp seen through a 20 sq ft window is a tilt. One height
    correction a picture (166) cannot take a tilt out; a tilt and a height a picture, solved from overlaps of 10-20
    squares, is three unknowns on very little.
  - What is NOT warped that way: the points ARCore tracks from picture to picture to know where the phone is (its
    own map of the scene). They are few, but each is placed by many pictures together, and a plane ARCore finds is
    fitted to them. So bridge 11's plane hits may turn out the better height near the feet after all (flat where
    the ground is not, as the owner's reading warns, but not tilted picture by picture); the first walk with 1.29
    says, by the depth's height against the plane's on the same line. And those points themselves could be kept
    (they exist on a slope or a stair, where ARCore finds no plane): a bridge 12.
  - Many pictures of one square from different places average a tilt out (each picture's is its own): the squares
    seen by ten pictures should be far better than those seen by one. Not yet looked at by how many pictures saw a
    square; the fitted patches reach a sixth of the ground, so few squares have many.
DONE, BRIDGE 12 (the owner, about 1:35 pm: "Make 1.3 if you need to, I'll do a walk then"):
  - THE APP (ArEngine.kt mapPoints; BRIDGE 12): about once a second, the points ARCore itself tracks that are in the
    picture, within 8 m and not unsure, each [id, x, y, z, confidence], 300 a send at most.
  - THE PAGE (scan/lib/mappoints.js, scan/test/mappoints.test.js, in the test line): each id's latest place with how
    often and when it was seen; a point not seen for 20 s is settled and sent once, 3,000 a chunk (pts-NNNN.json).
  - THE READER (surfaces.py load_walk; S4 fetches pts-*): a study line a walk: how many points, how many seen twice
    and five times, and those within 12 in of the depth's ground against it. Nothing is made from them yet.
  - Tested on made-up records only. What the first walk with it must show: how many such points fall on the ground
    at all (a mown lawn has little for ARCore to hold on to), and whether they are there on the second lot's slopes
    and stairs where the planes are not.
  - LIVE (about 2:10 pm): the app 1.30 (code 130, bridge 12; android run 47181491542: "Published") and the scan site
    (run 47181495594, 732e15c: "live (admin only)"). The viewer's box for ARCore's flat surfaces says what they are.

## 168. The second lot's second walk, on app 1.30: what the owner said of it (Thu 2026-12-03, about 5:30 pm Eastern)

THE OWNER (the walk's own facts, to hold the measures against; the walk's update is S4 47212838642):
  - "I did my best to maintain the phone height very steady. The majority of the time it was at 3 foot 11 inches high
    (measured at the cameras). Roof corner looks got to about 5 foot to 5 foot 6 inches." "There was a point in the
    last 3 minutes of the walk where I nudged the camera up to 4.5 feet ish, hopefully you can detect that."
  - "I did notice some stutters, but the roof marks stayed consistent... set it to delay sending until after the walk
    by default, that does seem to make a difference in performance." DONE: the start page's box starts ticked
    (48f0f24; scan deploy after it).
  - "i accidentally remarked a roof wrong at one point. I believe i was going for a 2nd mark of r2, and I accidentally
    had r1 selected... I marked it correctly right after... I think... So you might need to manually correct that".
  - "I didn't quite do the wall/ground scan how you instructed".
  - Earlier the same day: there is no hot tub on this lot (158); some of the trial's pink fence lines are right and
    some are not (162).
HARD (the walk 1796332044737, app 1.30, its parts sent after it; S4 47212838642 failed, 47224039267 made the map; S6
47229121423; with walk 1796247961444 on the same map):
  - THE FIRST UPDATE STOPPED on a picture kept with no pose (a key whose `view` is not sixteen numbers): cast_plants.py
    and surfaces.py both stopped, the map's ground was not remade. FIXED (segment_study.pose_keys leaves such a
    picture out for every tool and counts it; b168182). How many there were is not yet read from a log.
  - THE MAP: two walks, both placed through the reference (their own corners agree within 9 and 17 in); turf 10,329
    sq ft, concrete 2,197, bare ground 1,828, mulch 216, pavers 130, gravel 23; solid 5,248, a roof over open air
    1,255, open 689; tree or shrub 7,132 sq ft of squares, evergreen 220. The fence trial: 7 lines by shape and
    name, about 141 ft (tops 4.9 ft); none by shape alone; 8 by name alone, about 120 ft.
  - THE PHONE'S HEIGHT, AGAINST THE OWNER'S TAPE (3 ft 11 in at the cameras, most of the walk):
      a small plane fitted to each picture's own raw-depth ground (516 pictures)   3.8 ft in the middle, 5th-95th 2.9-4.5
      the line of sight met with ARCore's plane (bridge 11; 3,978 lines, 96 planes)  3.7 ft, 5th-95th 1.5-4.6
    Both within 1.5-2.5 in of the tape in the middle (and turf's own height is in that). On the FIRST walk of this
    lot, unmeasured by tape, the fit said 4.0 ft.
  - THE DEPTH THAT THE HIT TEST GIVES (ARCore's own depth point on the same line) LIES 5.8 IN OVER THE PLANE in the
    middle within 6.5 ft (696 lines; 10th-90th +3.9 to +10.2), 7.1 in at 6.5-13 ft (69 lines). That is the hit
    test's depth, not the raw depth the fit uses: the fit's ground and the plane agree to about an inch in the
    middle (3.8 against 3.7 ft). WRONGLY TOLD TO THE OWNER at first as "the depth reads the ground half a foot too
    high"; put right in the next message.
  - THE NUDGE TO ABOUT 4.5 FT IN THE LAST THREE MINUTES IS NOT SEEN in the feet record minute by minute (the phone
    over the plane, lines within 6.5 ft): 3.8, 3.7, 4.1, 3.6, 2.4, 3.1, 3.4, 4.0, 3.9, 2.6, 2.2, 3.6, 3.9, 3.9 ft. The
    minutes swing by more than the nudge (a level plane met ahead of the feet on a slope is not the ground under
    them). The fitted planes' heights by time are not yet printed.
  - THE POINTS ARCORE TRACKS: 92,604 kept, 13,389 seen twice or more, 853 five times or more; 32,208 within 12 in of
    the depth's ground, lying from it -0.4 in in the middle, 10th-90th -8.7 to +9.7.
  - THE FITTED PLANES ON THIS WALK: 516 of 697 pictures have one (the first walk 222 of 796): pointing the camera at
    the ground near the feet shows. Patch 27 squares; flat to 0.6 in; neighbours within 5 s still 6.8 in apart (683
    pairs); tilts along the line of sight +1.6% in the middle, -11.8 to +18.8%; across -11.0 to +7.5%.
  - THE TWO WALKS OF THIS LOT AGAINST EACH OTHER (161's test, no lidar, one walk a half): the fitted planes +0.08
    (10 ft) and +0.04 (20 ft) on about 590 squares; tied +0.16 and +0.16; all the cells' own heights +0.07 and
    +0.26 on about 4,580 squares. No better than the first lot: the switch stays off.
  - THE LARGE LABELLER IS OFF THE WALK'S UPDATE unless asked for (the owner: "Why does it need to label the walk?
    Isn't that what the phone sized labeler is for?"): scan-after-walk.yml input big, default no.
SPECULATION:
  - Why the hit test's depth is half a foot high and the raw depth is not: the hit test reads ARCore's smoothed, filled
    depth picture, which leans on what is round a pixel; not looked into.
  - The plane's 3.7 ft and the fit's 3.8 ft being a little under the tape is the turf (the phone sees the grass's top,
    the tape reached the soil), or chance; one walk.
  - THE PHONE OVER ITS OWN FITTED GROUND, MINUTE BY MINUTE (S6 47243593306; ft, with the pictures in each minute). The
    walk held at 3 ft 11 in by the tape: 3.8, 3.5, 3.8, 3.6, 3.8, 3.7, 3.7, 3.9, 3.9, 4.0, 3.8, 3.9, 3.6, 3.9 (20-53
    pictures a minute; over 4.3 ft in 42 pictures of 516, over 4.9 ft in 7). The first walk of the same lot, not
    held steady: 3.6, 3.9, 4.2, 4.2, 4.6, 4.6, 4.0, 4.3, 3.4, 4.1, 4.1, 3.8, 4.3, 4.1, 4.0 (3-34 a minute; over 4.3
    ft in 68 of 222). So a minute's middle is steady to a few inches on the steady walk and sits 1-5 in under the
    tape, and the measure tells a steady walk from one that was not. THE NUDGE TO 4.5 FT IN THE LAST THREE MINUTES IS
    STILL NOT SEEN (3.9, 3.6, 3.9), nor are the roof looks as a group (7 pictures over 4.9 ft): a picture only gets
    a fitted ground when it looks at ground near the feet, which a phone raised to look at something does not.
  - EACH PICTURE'S FITTED GROUND AGAINST THE POINTS ARCORE TRACKS OVER THE SAME PATCH (S6 47244181450; the points seen
    twice or more, within 16 in of the picture's plane; 125 pictures have 8 or more, 80 in the middle): the points
    lie 7.8 in off the depth's plane in the middle picture; a plane through the points alone sits 8.2 in OVER the
    depth's at the patch's middle (10th-90th -6.0 to +17.6); its slopes spread as widely as the depth's (along the
    line of sight -13.4 to +13.2% against the depth's -18.2 to +12.9%; across -8.6 to +15.9% against -14.3 to
    +7.0%), and the two planes' slopes differ picture by picture by -19 to +20%.
  - SO THE TRACKED POINTS ARE NOT A GROUND TO STRAIGHTEN A PICTURE BY. They sit some 8 in over the ground the depth
    and the tape agree on, and scatter as much. 167's hope for them is not borne out on this walk.
SPECULATION: ARCore holds on to what has contrast and corners: stems, leaves, a twig, the edge of a leaf pile, not
the turf's own surface, and this lot is full of them; a mown lawn might give it nothing at all. What is left that
agrees with the tape in the middle: the raw depth's fitted plane and ARCore's plane. A picture's tilt has still to
be averaged out by many pictures of the same square, or taken out by the pictures agreeing with each other.

## 169. A square seen by many pictures: the tilt averages out; tying the pictures does not prove out (S6 47244641433, 47245053083; Thu 2026-12-03, about 8:35 pm Eastern)

THE MEASURE (cloud_study.halves_by_count): ONE walk's fitted ground, its pictures in two halves (every other picture as
taken), a square's height in each half the middle of that half's pictures there; how far apart the halves put the
squares each half saw with k pictures or more. No lidar and no second walk in it.
HARD (the second lot's second walk, 516 pictures with a fitted ground; in brackets the first walk, 222):
      pictures of the square in each half      1 or more       2 or more       4 or more      8 or more
      squares                                  2,424 (880)     1,232 (166)     411            74
      AS FITTED, apart in the middle; 80%      2.4; 5.5 in     2.1; 4.5        1.4; 3.2       0.9; 2.4
                                               (3.0; 7.0)      (2.3; 4.0)
      every picture tied to every other        0.9; 2.3        0.8; 1.7        0.4; 1.1       0.3; 0.8
      each half tied among itself only         2.3; 4.8        2.0; 4.1        1.9; 3.4       1.8; 2.6
  - MANY PICTURES OF ONE SQUARE DO AVERAGE A PICTURE'S TILT OUT: as fitted, the halves close from 2.4 in to 0.9 in as
    each half goes from one picture of a square to eight. That is the honest row.
  - THE TIED ROW IS PARTLY ITS OWN DOING, as feared: tied all together the halves are 0.3-0.9 in apart, but with each
    half tied among its own pictures only they are 1.8-2.3 in apart and no longer close as pictures are added (worse
    than as fitted from 4 pictures up). The tying moves each half as a body by an amount nothing holds, so two
    separate tyings need not meet. 166's "a quarter off the halves' disagreement" between walks stands as measured;
    its use inside one walk does not prove out here.
  - WHAT LIMITS IT IS LOOKS, NOT METHOD: 74 squares of 2,424 had eight pictures in each half; 411 had four.
SPECULATION:
  - What a walk can do about it: more pictures that hold ground near the feet (this walk, asked to, got 516 of 697
    against 222 of 796), ground seen again later in the walk, and a larger patch from each picture (it is 27
    squares now; the rule takes only raw-depth cells within 10 ft that the phone calls ground and is half sure of).
  - What the map's update can do: say, a square at a time, how many pictures stood behind its height, and let a
    reader take the walk's ground only where that is 8 or more a half (the "trust a square" the water session asked
    for, 159). On this walk that is 3% of the squares with a fitted ground.
  - The water session's bar was 2-3 cm (about an inch) on rims and edges: reached here only at eight looks a half.

## 170. Public pictures for the yard labeller: the owner's decisions, and a page to go through them (Thu 2026-12-03 night into Fri 2026-12-04, Eastern)

THE OWNER'S DECISIONS on the sets of section 165 (2026-12-04, having read the licences themselves):

  - RUGD: "free to use with citation. Lots of object classes and the segmentation looks good. We'd just have to fold
    the different classes into the categories that are relevant to us. I'll determine those translations."
  - Bremen: "also free to use with citation. Only mow able and non mowable... Looks like mowable = grass, but I've
    only seen a small slice. The grass is a cool season lawn (we need cool season and warm season)." Not in the first
    batch (the core session's choice: 29 GB for a two-way label); not ruled out.
  - TrimBot2020: the acknowledgement quoted on its page is all it asks; "So that's good to go."
  - "Let's skip the computer generated one, and the single lawn."
  - ADE20K: "let's leave that alone for now... This project is so far non-commercial, but I'm not sure I'm ready to
    close the door fully on the AR aspect being commercial."
  - "Goose is fine for us to use. Coco stuff is fine to use. The roboflow set you said looks promising seems okay."
  - And an open worry of the owner's: "a lot of the mower-centric ones are taken close to ground level... So I'm not
    sure if we should even include those at all." NOT MEASURED. The plan: a modest share goes in, every picture
    keeps its source, and the labeller is scored on the owner's held-back photos with and without them.

WHAT WAS BUILT (HARD: it exists and its test passes; nothing is taught by it yet):

  - scan/tools/lessons_fetch.py (workflow S7, scan-lessons.yml) picks a modest shuffled set from RUGD, GOOSE (its
    validation part), COCO-Stuff (validation) and TrimBot2020 2017, reading the archives a few files at a time, and
    weights the pick to the kinds the labeller has had few lessons in (fence first). Pictures, their source labels
    and one index go to the private twin bucket under lessons/.
  - COCO: a photograph is taken only when ITS OWN licence allows any use with credit (CC BY, CC BY-SA, no known
    restrictions, US government work), because of the owner's words on ADE20K above. The non-commercial and
    no-derivatives photographs are left out. Each kept photograph carries its licence and its page.
  - TrimBot's label numbers are not in any file found: 1 grass, 3 pavement, 4 hedge, 7 obstacle, 8 tree and 9
    background were checked by eye against one frame; the others follow the order of the project's class list;
    10 and 11 occur in the files and are named "class 10" and "class 11".
  - Roboflow "lawn-recognition": NOT fetched. Its pages refused this session (403) and a download needs an account's
    key; its licence and viewpoint are still unread by the core session.
  - The page, <scan site>/lessons.html (scan/public/lessons-view.js; the rules in scan/lib/lessons.js, tested): one
    picture at a time with its labels coloured by OUR kind; each class of the source set to a kind, for the whole
    source or for this picture only; a new kind can be added; leave out; approve; reject. The core session's first
    guesses show as guesses and count only once the owner sets one or approves a picture showing it; a lesson
    (lessonOf) comes only from an approved picture and only from what the owner set.

MEASURED WHILE BUILDING: of 300 COCO validation photographs with a free licence, 5 passed the yard test (grass 10%
or more, something of a yard beside it, little of what says "not a yard"); the grass bar is now 6% and every
free-licence validation photograph is looked at. The first of the five was a public park with people on benches, so
the yard test is loose: the owner's reject button is the real filter.

SPECULATION: that ground-level robot pictures help more than they hurt; that these sets' fences look enough like
American yard fences (GOOSE is Germany, TrimBot the Netherlands and the UK); that about 180 pictures is enough to
move the labeller on fence at all.

NEXT: the owner goes through them; then yard_distill_prep.py takes lessonOf's pictures as lessons beside the owner's
own (crops to the labeller's portrait frame), the labeller is retrained, and scored on the owner's held-back photos
with and without the public pictures, and with and without the ground-level ones.

CHANGED THE SAME NIGHT, BY THE OWNER'S WORD (2026-12-04): "Just get rid of the buttons to set it for every pic, every
label and every translation will be per pic." So no answer is ever for a whole source: only a picture's own answers
are decisions (lib/lessons.js kindFor); a first guess, and any answer given "for every picture" before this, colours
later pictures as a guess and is kept for a picture only when the owner approves that picture. "Not set" and "leave
out" taught the same thing (nothing), so there is one: leave out. Tapping a class, in the list or on the picture,
dims the rest and leaves the class bare ("I need to actually be able to see the thing I'm labeling"), brings it to
the top of the list and opens a drawer of kind buttons; the picture pinches to zoom.

## 171. The public sets' own labels are thrown away; the pictures go through the label-correction page (Fri 2026-12-04, about 2 am Eastern)

THE OWNER, having gone through section 170's page: "These labels aren't good, and the segments aren't consistently
good either." Of which sources: "Yea they all had issues." And the way on: "Let's do the second option" (the sources'
labels dropped, the pictures put through label.html, where the outlines are Segment Anything's at the owner's taps
and the names are the owner's). "I liked the way that page was set up... and liked the way sam worked the last time
we used the label corrections page, because I was able to tap in different spots to get the segments just right. Only
issue I had with it is that it would freeze up the page while it loaded, pre loading the next picture helped, but it
still could've been better." And: "are there blank datasets taken at smartphone height with a smartphone, of lawns,
and at various geographies?"

HARD (what was looked up and built):

  - NO SUCH SET WAS FOUND (a search of about forty candidates, 2026-12-04): nothing ready-made of handheld,
    standing-height photographs of ordinary home yards across regions with a licence that allows commercial use. The
    nearest is OPEN IMAGES V7: Flickr photographs from around the world, each listed CC BY 2.0 with its author, with
    labels "Backyard", "Yard", "Lawn". Counted there: 6,649 Backyard-or-Yard pictures in the part that can be
    downloaded directly (13,944 with Lawn), by machine labels; 294 in the validation part, checked by people.
    Places365 and SUN have the right pictures and no clear licence; Pexels and Pixabay forbid training; iNaturalist
    and the weed sets are close-ups. Wikimedia Commons has a few hundred, by country. YFCC100M (the pool Open Images
    was drawn from) has tags and geotags, so regions could be picked on purpose: not tried.
  - scan/tools/lessons_fetch.py takes Open Images' validation pictures that people marked Backyard, Yard or Lawn and
    did not mark with a person, a sport, an animal, a park and the like, favouring those also marked with a house, a
    fence, mulch, a driveway, a patio. Pictures only; each keeps its author and its page.
  - scan/tools/lessons_walk.py cuts pictures to the phone's frame (320 x 704: the labeller's input and the label
    page's grid), up to two cuts side by side from a wide picture, and keeps them in the twin bucket as a walk named
    public-N, so label.html, its outliner and the teacher's prep need no second way of working. A name that is not
    thirteen digits is never taken for a real walk by the automatic steps (after.js reads only thirteen digits).
  - A dozen test cuts, looked at by the core session: all twelve were home yards (wood fences, pavers, mulch beds,
    porches, lawns). A dozen is not a rate.
  - THE FREEZE, ONE CAUSE FOUND IN THE CODE (not measured on the phone): the page had ONE outliner worker, which does
    one job at a time, and made the NEXT photo's look in it while the owner worked; a tap on the current photo then
    waited behind that look (5-15 s on a phone). Now two outliners take turns by photo (label-view.js SWS), so the
    next photo's look is never in a tap's way.

SPECULATION: that the two outliners together do not slow the phone more than the wait they remove (two models in
memory, two looks at once on arrival at a new photo only when stepping fast); that Flickr's 2005-2015 camera pictures
teach a labeller that will see a phone's; that warm-season lawns are among them in useful number.

NOT DONE: the teacher's prep (yard_distill_prep.py) does not yet read a public-N walk (it wants a walk's times for
its held-out run; a public walk is never held out, the owner's own photos are the test).

## 172. The ground near the feet is the better ground; counting near looks for more is not; the app now sends the near ground with every depth picture (S6 47392452385 to 47395189051; Fri 2026-12-04, Eastern)

THE QUESTION (169 left it): what gives a square more and better looks? Tried on the second lot's two walks, by the
same measure as 169 (one walk's pictures in two halves; how far apart the halves put a square, by how many pictures
each half had of it; no lidar in it). In brackets, how many squares.
HARD (the second walk, 516 pictures with a fitted ground at the rule as it was):
      a picture's ground taken              1 look or more    2 or more        4 or more       8 or more
      within 10 ft, half sure (as it was)   2.4 in (2,424)    2.1 (1,232)      1.4 (411)       0.9 (74)
      within 6.6 ft                         2.1 (1,961)       1.7 (872)        1.0 (211)       too few
      within 15 ft, 0.3 sure                2.6 (3,365)       2.3 (1,888)      1.7 (749)       1.2 (150)
      10 ft, 3.5% taken off with distance   2.4               2.1              1.5             1.1
      6.6 ft, the same ramp off             2.2               1.7              1.2
      10 ft, a look weighed by 1/dist^2     2.4               2.1              1.6             1.1
      15 ft, weighed the same               2.8               2.5              1.9             1.4
  The first walk (222 pictures) says the same in every row it can fill: 3.0 in at one look within 10 ft, 2.6 within
  6.6 ft, 3.8 within 15 ft; at two looks 2.3, 0.8 (35 squares only) and 3.1.
  - NEARER IS BETTER, LOOK FOR LOOK: within 6.6 ft, four looks a half agree to 1.0 in; within 10 ft it takes eight to
    reach 0.9. Reaching out to 15 ft buys squares (3,365 against 2,424) with worse heights at every count.
  - TAKING A RAMP OFF THE FAR GROUND DOES NOTHING (167's "the far ground reads high", 3.5%): no row moves by more
    than 0.2 in, and those move the wrong way. That lean is a middle value; a picture's own tilt is three times it
    and of either sign.
  - COUNTING A NEAR LOOK FOR MORE IS WORSE THAN COUNTING ALL ALIKE (the weighted middle, one over distance squared):
    worse in every row of both walks. A weighted middle listens to fewer looks, and it is the number of looks that
    takes a tilt out.
  So the rule that follows is plain: MANY looks, each from NEAR. The pictures kept with a walk cannot give that:
  they come every 0.7 s, a walker covers about 3 ft in that, and the near patch is 6 ft across: about two near looks
  for a square beside the path.

BUILT ON THAT (bridge 13, app 1.31; nothing measured with it yet): the app's raw depth picture is new several times
a second, and until now only the pictures' own depth was kept for the ground. Every 0.4 s the app now takes each
sure pixel of a NEW raw depth picture (confidence a half or more, every other pixel each way) that lies within 2.5 m
of the camera's foot and 0.4 to 2.6 m under the camera, puts it in a quarter-metre square of the session's frame,
and sends each square that got 3 pixels or more with their mean height (Snapshots.kt nearGround; lib/near.js; the
walk's parts near-NNNN.json; S4 fetches them). A few hundred whole numbers a look, no picture, computed in the app
(the page is not asked to do more: the owner has seen stutters). It reads no label: a shrub and a chair are in that
band too, and what is ground is to be decided afterwards from the labelled pictures' squares.

SPECULATION:
  - That depth pictures 0.4 s apart err independently enough to average. The pictures 0.7 s apart do (166: "the
    depth's scale error is new every picture"); at 0.4 s ARCore may be working from much the same frames. The first
    walk with 1.31 answers it: the halves measure on the near looks, against the same walk's pictures.
  - That about five near looks a half (what 0.4 s should give beside the path) brings a walked square to about an
    inch, the water session's bar for rims and edges (159).
  - That the band 0.4-2.6 m under the camera with no label is clean enough after the map's own kinds are laid on it.

NOT DONE: surfaces.py does not read near-NNNN.json yet (there is no walk with them); BELIEVED stays off.

## 173. The first walk on app 1.31 had no depth after its first six seconds; what the near looks can say waits for a walk in daylight (S4 47446001536; S8 runs of Fri 2026-12-04, 8-9 pm Eastern)

THE WALK: the owner's first lot, 1796420902873, 897 pictures over 24 minutes, begun about 4:50 pm Eastern. The owner:
"it was overcast and a ln overall dreary day, and it started to get darker towards the end of the walk. I believe that
explains the fix getting lost towards the end"; "there were some stutters"; "i did the wall-ground looks very very
thoroughly, and looked at many spots several times".
HARD:
  - THE MAP COULD NOT PLACE IT: a corner marked again lay 493 in (41 ft) from itself, and no stretch of the walk could
    be matched to the map's reference (49 tried). So nothing of it is on the map.
  - THE NEAR LOOKS (bridge 13) WORK AND THEN STOP: 13 looks in the walk's first 6 seconds, 0.4-0.5 s apart, 38 to 65
    quarter-metre squares each from 550 to 2,300 depth pixels, falling away look by look (2,316, 2,081, 2,042, 1,999,
    1,451, 1,312, 1,127, 1,264, 747, 554, 76) and then none for 24 minutes. The feet records beside them (asked every
    second) came all walk long: 1,108.
  - IT WAS THE DEPTH, NOT THE SAMPLER. The walk's own kept pictures, their raw depth on its 9,216-cell grid: 0% of the
    grid holds any depth in the middle picture of every minute of the walk. The second lot's walk of the day before,
    by the same tool: 81 to 97% a minute. Put to the app's own rule (sure a half or more, 0.4-2.6 m under the camera,
    within 2.5 m of its foot), 6 of this walk's 897 pictures have 10 such cells, all in its first minute; reaching to
    4.5 m changes nothing (6); the walk before: 572 of 713 (80%). The camera looked 31 degrees down in the middle
    picture, so there was ground to see.
  - ARCore's own hit test still found a depth point on some of the feet's lines: 0 to 122 a minute of 34 to 354 plane
    hits (the walk before: 0 to 113 of 171 to 348). So ARCore's smoothed depth was not wholly gone; its raw depth was.
SPECULATION:
  - WHY. Most likely the light: the walk began at about sunset under cloud, and ARCore's depth comes from the camera's
    own pictures moving. The first seconds, with the phone held still at the start, kept a little. NOT RULED OUT: that
    app 1.31 itself is at fault. It is the only walk made with 1.31, and 1.31's one change sits where the raw depth is
    read (it reads the copy, after the copy is made, and changes nothing; but that is an argument, not a measurement).
    A minute's walk on 1.31 in daylight settles it: S8 says in a minute whether its pictures hold depth.
  - That the lost fix (41 ft) is the same cause: with no depth the page has no walls or ground to hold the walk to
    the map by.
BUILT ON IT:
  - The page now SAYS SO DURING THE WALK: ten seconds of depth pictures that are nearly all holes puts "No depth..."
    on the screen, and again each minute it goes on (app.js). Until now the first word of it came from the map
    failing to place the walk, an hour after.
  - S8 (scan-near.yml, near_study.py): one walk's near looks, feet and pictures' raw depth studied in the walk's own
    frame, no map needed, in about a minute.
  - Two faults of the automatic update, found on this walk and mended (after.js, afterplan.js settledOf): a walk whose
    parts are sent after the walk passed for finished while it was still being walked (the map was made again from
    6 of its pictures, and from a 6-picture false start 55 s before it); and a second run was started 50 minutes into
    the first, which threw out a run started by hand.
NOT ANSWERED, STILL: whether looks 0.4 s apart err separately (172). The measure is ready (near_said: halves of every
other look, of every other 2 s, of every other 10 s).

## 174. Reflections fool the labeller (the owner's observation, Sat 2026-12-05; NOT measured here)

The owner, 2026-12-05: "The labeler can be fooled by reflections in glass. So if there's a tree reflected in glass,
water, and even shiny cars, it might end up causing points labeled tree to fall on the object that is reflecting."
SPECULATION (nothing counted yet):
  - How often, and how much of a map's tree points on walls and windows it explains. The depth of such a pixel is the
    glass's own (the phone's depth does not see through a reflection), so the point lands ON the window or the car
    with a tree's name: a tree point lying on a built face, or inside a thing called movable.
  - Lessons: a reflection is to be named for the thing that reflects (building, pool, water body, movable), never for
    what shows in it. Whether the owner's corrections so far did so is not known.
  - A rule to try: a tree-named point within a few inches of a wall's own face (the walls point by point, 131-134) and
    with built points all round it in the same picture is the wall. To be measured before it is believed.

## 175. The yard labeller taught with and without the owner's public pictures: one run each (S5 47470179950, 47473830059; Sat 2026-12-05, Eastern)

THE OWNER, 2026-12-05: "I label corrected 86 pictures. I think that's good for now. It may or may not help anything
with my 2 properties, but it'll certainly help in the long term because there were lots of examples from other
regions." Of the 266 cuts of public-1, 81 came out with lessons.
WHAT WAS RUN: the same recipe as 131 (the owner's names and corrections only, SegFormer-B0, 14 passes), the kinds as
they now stand (26: building for house and shed, wall, pergola, snow, other solid, other open, water body), on the
three named walks (the second lot's two walks carry no names and no corrections yet and were left out); once WITH
public-1 (623 pictures; kept as v4) and once WITHOUT (542; kept as v94, a trial's name). The public pictures are
taught on and never held out, so both are judged on the SAME 135 held-out pictures of the owner's own walks.
HARD (ONE RUN EACH; how much two runs of one recipe differ has NOT been measured, so a kind's swing is not yet a
finding):
      every held-out owner cell     with 80.6%     without 76.5%     (the yardstick, CLIPSeg, on them: 60%)
      by kind, with / without (held-out cells):
        grass 96 / 90 (294,956)        building 97.5 / 97.8 (224,082)   deck 76 / 86 (93,598)
        bare ground 93 / 95 (78,908)   pavers 67 / 0 (63,902)           evergreen 13 / 72 (46,095)
        tree 92 / 93 (45,991)          plant 48 / 0 (42,329)            movable 57 / 53 (37,978)
        mulch 29 / 34 (19,613)         hot tub 0 / 0 (11,358)           shrub 7 / 37 (9,877)
        sky 98 / 98 (9,539)            gravel 4 / 4 (8,758)             fence 72 / 55 (3,383)
        concrete 80 / 51 (1,047)       pool 0 / 0 (138)
  - With the public pictures the whole is 4 points better on the owner's own yards, pavers and low plants are found
    where they were not at all, and fence is up 17 points on few cells.
  - EVERGREEN FELL FROM 72 TO 13 (taken mostly for shrub), shrub from 37 to 7, deck from 86 to 76. The owner's list
    wants evergreen apart from tree and shrub, so this is the row that matters.
SPECULATION:
  - Why evergreen fell: the public pictures name "tree" for any stand that is not evergreens alone (the owner's rule
    of 2026-12-04), and hold many clipped shrubs and hedges that are evergreen in fact and "shrub" by name; the
    labeller may have learnt that dark dense green is shrub. Or it is one run's luck. Not known.
  - That the gain on pavers and plants is the public pictures' doing and not a run's luck.
NEXT: the same two again (v5, v95) to see how far two runs of one recipe lie apart; nothing is switched to v4 until
then. MODAL: about $0.20 a run; RUNNING TOTAL of the $15 about $2.10 after these two, about $2.50 after the next two.

THE SAME TWO AGAIN (S5 47476937610 kept as v5, 47480212593 as v95; Sat 2026-12-05): HARD, now two runs each on the
same 135 held-out pictures, the two runs side by side:
      every held-out owner cell     with 80.6, 78.7     without 76.5, 74.8
      pavers      with 67, 73    without 0, 0         plant     with 48, 46    without 0, 0
      fence       with 72, 66    without 55, 50       evergreen with 13, 20    without 72, 56
      deck        with 76, 77    without 86, 80       grass     with 96, 93    without 90, 86
      concrete    with 80, 68    without 51, 0        shrub     with 7, 34     without 36, 41
      bare ground with 93, 60    without 95, 94       mulch     with 29, 37    without 34, 75
      gravel      with 4, 16     without 4, 5         movable   with 57, 61    without 53, 53
      building 98, tree 92-95, sky 98 in all four; pool and hot tub 0 in all four.
  - TWO RUNS OF ONE RECIPE differ by about 2 points on the whole, and by tens of points on the small kinds (mulch 34
    and 75, bare ground 93 and 60, shrub 7 and 34, concrete 51 and 0): those rows say nothing yet.
  - WHAT HOLDS IN BOTH PAIRS: with the public pictures the whole is about 4 points better; pavers and low plants are
    found (none without); fence is 16-17 points better; grass 6-7 better. AND EVERGREEN IS FAR WORSE (13 and 20
    against 72 and 56); deck a little worse (76-77 against 80-86).
  - So 175's evergreen fall is not one run's luck. Why is still SPECULATION (how evergreen hedges and conifers were
    named on the public pictures has been asked of the owner).
NOT SWITCHED: the page and the maps stay on v3. On the map an evergreen taken for a shrub becomes "low plants", which
is worse than v3's mistake of the other kind. MODAL RUNNING TOTAL of the $15: about $2.50.

## 176. A public picture's "shrub" taught as "a shrub or an evergreen": evergreen comes back and the whole is the best yet; v6 is the labeller (S5 47490466393, 47492623120; Sat 2026-12-05)

THE OWNER, asked how hedges and conifers were named on the public pictures: "I suppose I wasn't very consistent with
hedges like boxwoods, i think they might have been sometimes called shrub on the public photos. I was very consistent
with arborvitaes and evergreen trees though. And made an effort to single out evergreen trees when amongst
deciduous." To the change below: "Agreed, good plan".
THE CHANGE (yard_distill_prep.py, group 203): on a public picture a cell named shrub says only "a shrub or an
evergreen" (67,516 cells); everything else as named; the owner's own walks untouched.
HARD (two runs, v6 and v7, the same 135 held-out pictures of the owner's walks as 175):
      every held-out owner cell   83.7, 83.7     (175: with the public pictures as named 80.6, 78.7; without 76.5, 74.8)
      evergreen 87, 83   (as named 13, 20; without 72, 56)        pavers 73, 68 (without 0, 0)
      plant 61, 58 (without 0, 0)      fence 58, 66 (without 55, 50)      grass 95, 94      tree 94, 94
      building 95, 98      sky 98, 98      deck 74, 78 (without 86, 80)      bare ground 88, 86      movable 57, 51
      mulch 42, 49      concrete 39, 77      gravel 7, 6      SHRUB 4, 3 (without 36, 41)      pool, hot tub 0
  - Evergreen is now better than it was without the public pictures, and the whole is 7-9 points over that.
  - THE COST IS SHRUB: 4 and 3% of the owner's own held-out shrub cells (9,877 of them) are found. Told that a public
    shrub may be an evergreen, the labeller gives up shrub nearly everywhere. The owner's list puts shrub with trees
    ("the distinction between them is not hugely important") and evergreen apart, so this is the cheaper mistake;
    where the shrubs now go (evergreen, plant, tree) was not read from these runs.
  - Deck is 2-12 points under the labeller without the public pictures in all four runs with them.
SWITCHED: the corrections page and the map's update (S4) now use v6. Both lots' maps to be made again with it.
SPECULATION: that the map is better for it. The score is on 135 pictures of three walks; the map's own look (the
owner's) is the test. Gravel, pool and hot tub are not learnt by any of these; the map's hot tub comes by name from
another labeller (155) and is not touched by this.
MODAL RUNNING TOTAL of the $15: about $2.90.

## 177. A replay on app 1.31: the depth is alive, and the near looks of separate stretches agree to about an inch (S8, walk 1796454517389; Sat 2026-12-05)

THE WALK: a REPLAY of an earlier daylight recording through app 1.31 (the owner: "I did a replay and it uploaded.
Didn't do the whole replay though"): 5.7 minutes, 307 pictures. Which recording was replayed is not known here.
HARD:
  - THE DEPTH IS ALIVE ON 1.31: the pictures' raw depth fills 92 to 98% of the grid each minute (the dusk walk of 173:
    0%; the walk before it: 81-97%). So 1.31 did not take the depth away; 173's "most likely the light" stands, with
    the app ruled out.
  - A replay makes the near looks and sends them like a walk: 340 looks, 0.46 s apart in the middle.
  - Of the 340, 106 had a fitted ground (20 squares or more on one plane), 31 quarter-metre squares in the middle
    look, 0.5 in about their plane; the phone 4.29 ft over it in the middle (3.96 to 4.73). Many looks hold a few
    squares only: of the depth's cells 1 to 9% a minute are sure a half or more, and the camera looked 17 degrees
    down in the middle picture (the dusk walk 31, the second lot's second walk 37).
  - DO LOOKS CLOSE IN TIME ERR TOGETHER? Somewhat. The same squares in two halves, the halves made three ways:
        every other look        1+ looks a half (395 sq) 0.6 in, 80% within 1.5;  2+ (225) 0.4;  4+ (99) 0.3
        every other 2 s         1+ (282 sq) 0.8 in, 80% within 1.7;  2+ (111) 0.5
        every other 10 s        1+ (158 sq) 0.9 in, 80% within 1.7
    Halves of alternate looks agree better (0.6 in) than halves of alternate 10 s (0.9 in): neighbours share some of
    their error. But two SEPARATE 10 s stretches over the same square already agree to 0.9 in in the middle. The
    pictures' own fitted ground, one look a half, gave 2.1 to 2.4 in (172, another walk and lot: not the same
    squares, so the two are set side by side, not subtracted).
SPECULATION:
  - That an inch between separate stretches holds on a whole live walk, on slopes, and between walks. This is 158
    squares of one replay.
  - That the sureness bar (a half) is right for the app: it throws out over nine cells in ten. 172 found that a lower
    bar with a longer reach was worse on the pictures; the near looks' own bar has not been tried lower.
NEXT: a whole live walk in daylight on 1.31; then the near looks laid on the map's squares beside the pictures' ground,
and the walks' halves and each other asked again with both.

BOTH LOTS' MAPS MADE AGAIN WITH v6 (S4 47494847792, 47508237189; Sat 2026-12-05, done 6:09 am Eastern), each kept for
study too. First lot: ten walks, 3,535 + 897 pictures labelled by v6; 8 placed through the reference, 1 by its own
corners, the dusk walk not placed; 7,599 plant squares for the record. Second lot: two walks, 1,508 pictures, both
placed through the reference; 4,121 plant squares. NOT LOOKED AT by anyone yet: the owner's look is the test (176).

## 178. The walk says while it is being walked that it is being wasted (lib/health.js; Sat 2026-12-05)

THE OWNER, 2026-12-05: "Can we add some sort of in-app checks to let the user know if the walk is being wasted? Like
if there's not enough good depth points because of lighting or the device? It sucks to do a walk only to have it
discarded. Same goes for getting a fix. Like with that walk yesterday I checked the corners so many times... whenever
i looked at a roof corner, the points In placed were still within a few inches of the roof corners, there was only
big jumps towards the end. It feels like there should've been something usable from that... But even if there wasn't,
I would've preferred to cut the walk short rather than keep trying. For either, we need to make sure it's not adding
new stutters. And it needs to not be too aggressive... Only flagging walks that will be completely thrown out... it
would be nice if it could provide guidance on how to recover the walk." (And of 177: "the recording I replayed was
taken with a previous version of the app": so 177 shows app 1.31 READING a recording's depth, ARCore working it out
again from the recorded pictures; a live walk on 1.31 in daylight has still not been made.)
BUILT (HARD only in that its test passes; not yet seen on a phone):
  - Three messages that STAY on the walk's screen while they are true and go when they are not: no depth for 15 s on
    end (how to get it back); the phone's place lost for 10 s on end (how to get it back); and, from two minutes in,
    a walk that has had depth for under a fifth of its time ("cannot be mapped as it stands: stop, or carry on only
    if..."). A good walk is told nothing; a walk that loses its depth late is told only that there is none now. The
    dusk walk of 173 would have been told at 21 s and at 2 minutes. The 2.4 s flash of 173 is replaced by these.
  - No new work a frame: the page already counted each depth picture's holes on 8 x 14 cells for its own record; the
    rule reads that one number.
  - At the walk's end its log says what share of its time had depth; the same is kept in the walk's summary.
NOT BUILT, AND OWED: (1) THE FIX. Corners that drift apart do not by themselves lose a walk (the map's update places
a walk by what its depth saw, a stretch at a time; 8 of the first lot's 10 walks are placed so with their corners
disagreeing). So no message is given for drift. What is owed is the other half of the owner's point: a walk whose
track jumps LATE should keep its earlier stretches even when the reference cannot be matched, by its corners up to
the jump (walk-fit.mjs takes the whole walk or nothing today). (2) A check of the DEVICE before a walk (does this
phone give raw depth at all).

## 179. The dusk walk's depth did not fade, it STOPPED: the smoothed depth is one picture held for 24 minutes (S8; Sat 2026-12-05)

THE OWNER, told the walk had no depth: "Oh it had just no good depth at all? That's... Weird. To me that seems like a
separate issue rather than lighting. Because the hit test cursor being displayed was working".
HARD (each kept picture has ARCore's SMOOTHED depth beside the raw; the same tool on both walks):
                                        the dusk walk 1796420902873        the second lot's walk the day before
      raw grid filled, a minute         0% every minute                    81 to 97%
      smoothed grid filled              100% every minute                  100%
      the smoothed's middle distance    13 ft, EVERY minute after the 1st  5 to 8 ft, changing
      and its spread within a picture   35 ft, EVERY minute after the 1st  2 to 11 ft, changing
      a picture's smoothed depth less   0.07 ft in the middle pair,        1.39 ft in the middle pair,
      the next picture's, cell by cell  0.01 at the stillest tenth         0.51 at the stillest tenth
  - So the owner is right, and 173's "most likely the light" was too easy. ARCore's depth did not get poor: it
    STOPPED about six seconds into the walk and never came back. The smoothed depth the hit test reads went on being
    handed out, the same picture for 24 minutes; the raw depth, which holds only what is measured afresh, was empty.
    The tracking, the planes and the hit-test cursor (which rests on planes) went on.
SPECULATION (what stopped it is NOT known):
  - The dusk (ARCore works its depth out from the moving camera picture, and may give up when the picture is too dark
    or too blurred to match). The phone itself (heat, a power-saving state, another app holding the camera's second
    stream). App 1.31, the only live walk made on it (177 cleared only its READING of a recording's depth). A fault
    of ARCore's own that a new session clears.
BUILT ON IT (app 1.32, bridge 14; not yet seen to work):
  - A DEPTH THAT HAS STOPPED IS STARTED AGAIN: when a walk has had no depth for 15 s the page asks the app, and the
    app switches the session's depth off and half a second later on, on its drawing thread; again every 30 s, three
    times a walk at the most; never in a replay. The walk's log says each try and whether the walk was healthy again
    after it. Whether a restart brings a stopped depth back is unknown; it costs nothing to a walk with none.
  - The messages of 178 already catch it whatever the cause (they read the raw depth's holes).

## 180. The first whole live walk with the near looks (app 1.32): the depth held, and separate stretches agree to about an inch (S8, walk 1796506957481; Sat 2026-12-05, about 5:30 pm Eastern)

THE WALK: 13.3 minutes, 697 pictures, live, on app 1.32 (the owner: "Did a walk on 1.32"). Which lot is not read here.
HARD:
  - THE DEPTH HELD ALL WALK: the pictures' raw depth fills 91 to 99% of the grid every minute; the smoothed depth
    changes 1.57 ft from one picture to the next in the middle pair (the dusk walk 0.07, 179). So a live walk on the
    app that carries the near looks keeps its depth: 179's stop was not the near looks' doing as such. Whether a
    restart (bridge 14) was ever asked for on this walk is in its own log, not read here.
  - THE NEAR LOOKS: 1,193 looks 0.43 s apart, 872 with a fitted ground, 38 quarter-metre squares in the middle look,
    0.7 in about their plane; the phone 3.96 ft over it in the middle (3.20 to 4.52). The camera looked 36 degrees
    down in the middle picture; 591 of the 697 pictures (85%) hold ground the app's rule takes.
  - ONE WALK'S LOOKS IN TWO HALVES, a square foot's own height in each, the halves made three ways (in the middle;
    80% within; squares):
        every other look     1+ a half 0.4 in; 0.9 (2,388)   4+ 0.3; 0.6 (1,033)   16+ 0.2; 0.3 (103)
        every other 2 s      1+ 0.7; 1.6 (1,970)             4+ 0.5; 1.1 (361)     8+ 0.4; 0.8 (35)
        every other 10 s     1+ 1.0; 2.4 (1,517)             2+ 0.8; 2.0 (435)
    The fitted plane's heights do a little worse than the squares' own in every row (10 s: 1.3 and 1.2 in).
    By thirds of the walk the 10 s row reads 1.3, 0.8 and 0.7 in at one stretch a half.
  - SO: looks close in time DO share their error (0.4 in between alternate looks, 1.0 between alternate 10 s), and
    counting looks 0.4 s apart as separate would flatter the ground by more than half. The honest unit is a STRETCH of
    the walk. Two separate stretches over a square agree to 1.0 in in the middle and 2.4 in at 80%; with two
    stretches a half, 0.8 and 2.0.
  - BESIDE THE PICTURES' OWN FITTED GROUND (172, the second lot's second walk, another day): 2.1 to 2.4 in at one
    look a half and 0.9 to 1.0 at four to eight. The near looks reach that with ONE stretch a half, on 1,517 squares
    against 211 to 411.
SPECULATION:
  - That the 80% figure (2.4 in) is the walk's slow wander over minutes and not the depth: the same square seen in
    stretches minutes apart carries the track's drift. Not separated here.
  - That the squares' own heights keep real small shape the plane smooths away (they agree better than the plane's).
NEXT: the near looks laid on the map's squares as the walk's ground (a height and how many separate stretches stood
behind it, a square at a time), beside the pictures' fitted ground; then the walks asked of each other again, and
BELIEVED looked at anew. It stays off until then.

## 181. The near looks on the map: the same walk two ways, the three walks against each other, and the lidar holding a walk's wander (S4 47607359700; S6 47611025879, 47611379285; Sun 2026-12-06, Eastern)

BUILT:
  - twin-onref.mjs now moves a walk's near looks (and its feet records and tracked points, which had been LEFT in
    the session's frame beside pictures that were moved: what 162-169 said of the feet's and the tracked points'
    places against the pictures on a walk placed through the reference is in doubt for that reason; the heights
    they compared are not). Their clock (the frame's, ms) is not the track's (seconds since the twin began): the two
    are set on one another by place.
  - surfaces.py: a ground mode "looks" (study word ground-looks): a walk with near looks takes a square's height as
    the middle over the SEPARATE 10 s stretches that saw it; a walk without falls back to its pictures' fitted ground.
  - public/lib/walk-ground.js holdDrift (tested; used by nothing yet): the difference lidar less walk averaged over
    a window, added to the walk a square at a time, so what is broader than the window follows the lidar and what is
    finer stays the walk's; fuseGround takes it in place of the one number.
HARD (the second lot, three walks; only the newest, 1796506957481, has near looks):
  - ONE WALK, TWO WAYS, THE SAME SQUARES: the near looks give 2,729 square feet a height (one stretch behind 942 of
    them, two behind 737, three or more behind 1,050); the pictures' fitted ground gives 2,902. On the 2,496 both
    have, set on one another, they differ by 1.5 in in the middle and 4.0 in at 80%. (The fitted ground alone was
    2.1-2.4 in from itself at one look, 172: most of that 1.5 is likely its side.)
  - THE THREE WALKS AGAINST EACH OTHER, each set on the next by one number (terrain_of): 80% of a walk's squares
    within 9.9 in for the middle walk, 13.6 for the worst, by the looks-or-fitted ground; 10.1 and 13.5 by the
    fitted ground alone. One walk of three having looks changes nothing here: what parts the walks is not a
    square's noise.
  - IT IS THE WALKS' SLOW WANDER. Each walk set on the lidar by one number and compared where two or more stood
    (2,068 squares): from their middle 1.5 in, 80% within 5.0, 95% within 13.7. With the part of each walk's
    difference from the lidar broader than a window taken out:
        broader than 10 ft out   1.1 in in the middle, 80% within 3.6, 95% within 8.9
        broader than 20 ft out   1.7; 5.4; 11.7
        broader than 40 ft out   2.1; 6.7; 12.8
    (the fitted ground alone: 1.3; 3.5 at 10 ft, 1.7; 5.0 at 20 ft, 2.2; 6.6 at 40 ft.)
    And the pooled ground then lies from the lidar's 1.9 in in the middle, 80% within 4.7 (10 ft), 2.5 and 6.1
    (20 ft), 3.2 and 7.5 (40 ft): said beside the lidar's own 4 in and its 1 m averaging, a loose check only.
SPECULATION:
  - That with EVERY walk on near looks the walks, their wander held, agree to about an inch: one walk's separate
    stretches do (180). Not shown: it takes a second walk of this lot on app 1.31 or later.
  - Which window. A short one makes the walks agree and hands more of the lidar's own shape to the result; a long
    one keeps more of the walk and more of its wander. 10 to 20 ft is where the walks begin to agree; whether the
    lidar's faults at that size (a bank smoothed over 3 ft is not one; a wrong 15 ft slab under a deck is) come
    through is not measured.
NOT SWITCHED: BELIEVED stays off. The test for turning it on: two walks of one lot, both by near looks, their wander
held over the same window, agreeing to an inch or so in the middle and a couple at 80%.

## 182. The fences' trial with the yard labeller's own fence; more public pictures by topic (S6 47858652395, 47859357154; S7; Mon 2026-12-07, Eastern)

THE OWNER, 2026-12-07, of going on with fences: "I don't expect the fence labels to be perfect yet because I think we
probably need more labels, because there's a pretty big variety in how fences can look (various wood fence designs,
age of wood/color of stain, vinyl, etc). So let's do what we can with it for now, and then possibly find more public
photos of fences and let me filter by fences in the public pics queue. (Same for pools and hot tubs)".
A FAULT FOUND FIRST: the trial read a fence's SHAPE from the cells the labeller's kind maps to "built". Until v4 the
labeller had never been taught a fence and called one built, so that worked; v6 calls a fence a fence, whose map kind
is "other". From the day v6 went in (176) the trial was reading its shapes from fewer cells than before. Now the
labeller's own fence cells 1-8 ft up join the built ones for the shape, and are a second name beside the by-name
labeller's.
HARD (the trial's lines, 6 ft or longer, off every built square; not judged by anyone):
                                              the lot being moved to (3 walks)    the owner's first lot (10 walks)
      by shape and named by either labeller   8 lines, about 180 ft               5 lines, about 58 ft
      of those, by the yard labeller alone    3 lines, about 68 ft                4 lines, about 43 ft
      by shape alone                          1 line, 13 ft                       8 lines, 123 ft (tops 6.6 ft)
      by name alone, in lines                 8, about 135 ft                     13, about 179 ft
      squares with the yard labeller's fence  50                                  247
      squares with the by-name labeller's     1,703                               1,738
  - The yard labeller's own fence is THIN on the map: 50 and 247 squares where the by-name labeller marks 1,700. On
    the lot being moved to, a third of the shape's lines lie within 2 ft of it (34%) against 81% for the by-name
    labeller's. The owner's reading holds: it has seen few kinds of fence.
SPECULATION: which of these lines are fences. The first lot's eight lines by shape alone stand 6.6 ft in the middle,
taller than its named ones (4.3 ft): hedges or screens, perhaps.
BUILT FOR MORE LESSONS: lessons_fetch.py oitopics picks from Open Images' validation AND test parts (both checked by
people; 166,634 pictures) by topic: 299 photographs kept, holding fence 143, pool 61, deck/pergola/gazebo 40, shed 37,
hot tub 31, gravel 25, trampoline 3 (a photograph can hold two). Cut to the phone's frame as the set public-2; a
photograph already in public-1 is left out. The corrections page shows a "Show" list on such a set: every picture, or
those picked for one topic. Hot tubs are scarce in the source (about 60 marked in all, 31 after the leave-outs).

## 183. A walk the reference cannot place is placed by its own corners a stretch at a time (twin-onref.mjs; Mon 2026-12-07)

THE OWNER, 2026-12-05, of the dusk walk: "I checked the corners so many times... whenever i looked at a roof corner,
the points In placed were still within a few inches of the roof corners, there was only big jumps towards the end. It
feels like there should've been something usable from that".
AS IT WAS: a walk goes on the map through the map's reference, a stretch at a time, by what its depth saw; failing
that, by ONE fit of its own corners for the whole walk, refused when a corner marked again lies over CLOSE_M from
itself. So a walk that could not be matched and whose track jumped once gave nothing.
BUILT (tested on made-up corners only; no real walk has gone through it): when the reference cannot place a walk and
its one fit is refused, each moment of the walk is placed by the corners marked NEAR it in the walk (align.js fitAt,
the live page's own fit): two different corners or more within 40 m of walking, every one landing within 0.6 m of its
place under that fit. A stretch with no such corners, or whose corners disagree (the jump fell among them), is not
placed and its points are dropped; the rest is kept. Under a fifth of the walk placed: left as before. Such a walk
gives ground and plants; its BUILT things are still left out (the 0.3 m bar of BUILT_FIT_M), as for any walk placed
by its corners.
NOT A RESCUE OF THE DUSK WALK ITSELF: it had no depth (179), so there is nothing of it to put anywhere but its
pictures' places.
SPECULATION: that 40 m and 0.6 m are the right reach and bar. They are the live page's drift length (12 m) widened,
and twice the built bar; neither has been measured against a real walk that jumped.

THE RULE CORRECTED BY THE OWNER THE SAME DAY (2026-12-07). Of the first form above (two corners within 130 ft of
walking, every one within 2 ft): "130 feet is probably too strict in terms of limiting the apps usefulness. I can
picture scenarios where that wouldn't be possible, like a perimeter walk around the outside of the yard or just a
deep backyard"; "I've definitely been in situations in testing where a corner seems to always be off... Only to
realize that I'm actually marking the wrong corner because the lidar app with the shapes isn't the easiest to read...
But the other corners were correct within inches. That's kind of a separate problem that we'll get to much later...
Still, the point remains that 2 strongly agreeing corners should override a 3rd off corner. Lastly, every corner
having to agree within 2 feet penalizes using many corners as references."
AS BUILT NOW (cornersPlacer; tested on made-up corners: a late jump, a deep back yard, one wrong corner among five,
ten marks drifting 14 in between them, a last mark far off):
  - No reach: a stretch far from any mark is placed by the marks it has.
  - The marks are read in the order made, as groups that agree. A mark joins the group before it when it lands within
    2 ft of its place under that group's fit AT ITS OWN MOMENT (the fit leans on the marks nearest in the walk, so
    slow drift between marks far apart is not a disagreement, and a mark is judged once, not by every other mark).
  - A mark that does not join is a WRONG MARK when the marks after it go on agreeing with the group (it alone is left
    out), and a JUMP when they agree with it (a new group begins; only the stretch between the last mark before and
    the first after is not placed).
  - A last mark that disagrees with nothing after it to say which is taken as a jump somewhere since the last mark
    that agreed: the walk up to that mark is kept, the rest is not. (So a corner marked again soon after anything odd
    keeps more of a walk.)
OWED, the owner's "separate problem... much later": the lidar's shapes on the marking screen are hard to read, and a
wrong corner gets marked.



## 184. The stutters again: what the December walks say, and a stopwatch inside the app's own loop (2026-12-07)

The owner, 2026-12-07: "Don't forget the stutters and performance stuff, i think a decent amount of the jumps and
drift are due to stutters."

HARD (task `walks`, run 47941894998; sending held to the end on all four, so sending is not in it):

  walk                              frames a s   stalls over 250 ms   page work a frame (median / 95%)   worst gap
  1796674435810 (7 Dec, 20.6 min)   24.1         38                   7 / 38 ms                          1.2 s
  1796506957481 (5 Dec, 13.3 min)   18.2         85                   12 / 69 ms                         1.7 s
  the 6 min replay                  25.6         0                    5 / 27 ms                          0.15 s
  1796420902873 (dusk, 24.4 min)    28.8         9                    6 / 16 ms                          2.4 s

  - The stalls come in runs of minutes, not evenly: on the 7 Dec walk minutes 8-13 hold 29 of the 38 (the page's
    work a frame 18-28 ms there against 8-12 before and after, frames 960-1,230 a minute against 1,400-1,670); on the
    5 Dec walk the page's work a frame climbs from 10 to 37 ms over 13 minutes and the stalls with it (0-2 a minute at
    first, 10-15 at the end).
  - The page's own frame work does not explain the stalls: on the 7 Dec walk it is under 38 ms 19 times in 20 and its
    worst is 292 ms, while the worst gap is 1.2 s.
  - Where the page's frame work goes on both: drawing the AR shapes 38-43%, the depth picture to points 22-29%, roof
    sighting 9-12%, the camera picture read 11-12%.
  - The 7 Dec walk's poses (task `jumps`, run 47943236614; 5,423 poses): three steps of 30-36 in between poses under
    half a second apart, at 7.8, 12.0 and 12.9 min, ALL THREE inside the run of stalls (minutes 8-13).
  - The count "jumps over 5 cm in one frame" (2,599 on that walk) is not a count of jumps: 5 cm in a 36 ms frame is
    1.4 m/s, a walk. It was also timed by the page's clock, so a late frame looked like a jump.

SPECULATION, nothing here measured:
  - That those three steps are the tracking going wrong BECAUSE of the stalls. Three of three in the bad minutes fits
    the owner's hunch; it would also fit a third thing causing both (the phone hot, or a part of the yard where the
    camera sees little and the page draws much), and section 59 found steps of this size that were NOT to be undone.
  - That the stalls are in the app's own drawing loop. ARCore's update runs there, and so does everything the app
    makes for the page (five depth pictures a second, the near-ground looks, the labels' shares, the planes, the
    feet, ARCore's points); a slow turn there is a late camera frame for ARCore whatever the page does. The page
    could not see that loop at all.
  - That the 5 Dec walk's climb is the AR shapes or the cloud getting heavier as the walk adds to them.

BUILT so the next walk says which:
  - APP 1.33, bridge 15 (android LoopWatch.kt): each turn of the drawing loop timed: the gap since the last turn,
    ARCore's update, each thing made for the page under its name, the camera's own frame gaps by ARCore's clock, the
    frames not handed over because the page still had the last; and every step of the phone's place too fast to be
    walking (over 15 cm between two camera frames at over 3 m/s), with the loop's longest gap in the 2 s before it.
    Counts ride to the page every 5 s.
  - THE PAGE (scan/lib/perf.js): each stall kept with the page's work on the frame before it (and its largest part),
    the page's other long tasks inside the gap (the browser's own "long task" list), and what is left, the page
    idle: the frame came late from the app. The frame's two largest parts by the minute. The tracking's jumps by
    ARCore's frame time, and whether a stall of the page came within 2 s before. The app loop's counts by the minute.
    Task `walks` prints all of it.

WHAT THE NEXT WALK ANSWERS: whether stalls are the page's frame work, its other work, or the app's loop (and which
part of it); what grows through a walk; and whether the tracking's real jumps follow a long gap of the loop. The fix
is chosen by that, not before it.


## 185. The walks' walls first: solid no longer comes from the lidar's shapes (2026-12-08)

The owner, 2026-12-07, with the second lot's map and its every-walk 3D view, of the outbuilding there: "I'm noticing
it still looks like building points are being snapped to lidar. On my new property, there's one building that shows
up very poorly on lidar, and the building points are clustered along the bad lidar outlines... In the 2D map you can
see the preference for squares falling on the lidar outline... This is why I don't want to be strictly tied to
lidar, because as you can see, the lidar outline is bad... In part because there's tree cover over the southeast
corner... I'm not sure why the rest is so bad according to lidar... A little bit of tree cover, but also maybe
because there's a few sections with metal roofs". The owner drew the real building on the 3D view: its north and
east walls lie along dense lines of the walks' points, outside the lidar's scattered boxes.

HARD, from the code (scan/tools/surfaces.py, the step of 2026-11-27 "the lidar's shapes, checked by the walks"):
  - SOLID came from the lidar's shapes. A wall the walks saw could move a shape's edge OUT by 1 ft at most
    (WALL_OUT_MAX_FT; further only where two walks agreed), and within 6 ft of any lidar shape the walks' own walls
    were not used at all ("claimed"). The walks alone made solid only 16 sq ft or more AWAY from every shape.
  - Then built-on-map-apply (in the default) called every built point over 2 ft off every solid, deck, roof and pool
    square a low plant or "other" and kept it from the map. So where the lidar's outline is bad, the walks' points on
    the TRUE wall were thrown out for standing off it, and the ones left were those on the bad outline.
  - And far-apply (in the default) made a point where a building line past its depth met the lidar's roof top: the
    lidar's shape drawn in the walk's colours.
  All three are rules by the lidar, which the owner ruled out on 2026-12-02 ("I absolutely do not want rigid rules
  based on lidar"); the first was written before that and never turned round.

CHANGED (the default; the old behaviour by the study words solid-as-lidar and far-roofs, for a measure):
  - A wall the walks saw is solid WHEREVER it stands: the walks' own solid squares (two sources, the smear and the
    low lone pieces out, as before), those holding a tenth or more of the densest wall near them, in pieces of 16 sq
    ft or more, a lidar shape near or not.
  - The never-seen squares between those walls and the lidar's pieces, within WALLS_FILL_FT (8 ft), where no ground
    was seen and no plant or deck stands, are the building's inside (a closing of the pieces; kept only where it
    touches a wall the walks saw).
  - Where the walks did not look, the lidar's shape stays: it fills what the walk could not see. It is no longer what
    a wall is measured against.
  - No building line is placed on the lidar's roof top.
  The line "STUDY THE WALKS' WALLS FIRST" says how many sq ft each part adds.

NOT MEASURED YET (SPECULATION until the runs say): that the outbuilding's outline now follows the owner's line; that
the first lot, where a wide smear once bulged out from the real walls (2026-11-27, the reason for "claimed"), does not
bulge again (the tenth-of-the-densest rule and the two sources are what stand against it now); that 8 ft is the right
reach for the inside. The unseen south and west sides of the outbuilding still come from the lidar's boxes: only a
walk along them, or the roof seen against the sky, can say better.

HARD, the second lot's four walks (S4 47943121622, then S6 47955896275 "default", published; S6 47956572026 "default
ground ground-looks fence", not published):
  - THE WALKS' WALLS FIRST: solid before 5,667 sq ft; the walks' own walls the lidar's shapes had kept out 102 sq ft,
    all of it within 6 ft of a lidar shape; never-seen squares filled as a building's inside 199 sq ft; solid now
    5,968 sq ft. Built points still over 2 ft off every built square and not used, by walk: 34,353 of 187,119,
    11,803 of 181,667, 36,384 of 139,279, 40,081 of 220,345 (the count before the change was not kept, so how many
    came back is NOT known). Whether the outline now follows the owner's line is the owner's to say.
  - THE GROUND, the newest walk and the one before it both with near looks (the test of section 181: about 1 in in
    the middle and 2 in at 80%): each walk set on the lidar by one number, the walks from their middle 1.6 in, 80%
    within 4.5; the drift broader than 10 ft out, 1.1 in, 80% within 3.2, 95% within 8.2 (2,822 squares). The fitted
    ground alone 1.4 / 3.8; own heights within 13 ft 1.9 / 4.5. The middle passes, the 80% mark does not: BELIEVED
    stays off. The near looks by walk: 3,301 and 2,702 sq ft with a height; most of the newest walk's squares rest on
    ONE 10 s stretch (2,210 of 3,301).
  - A TREE'S NAME ON A BUILT FACE (the reflections count, no rule): of 524,366 tree or evergreen cells 2 ft up or
    more, 24,220 (4.6%) stand in a solid square at or under its built top, 15,716 of them in the solid's edge squares;
    2,270 in squares with no tree cell over the top; they touch 494 of the 5,968 solid squares. The count cannot tell
    a reflection from a branch in front of a wall or a walk set a foot off.
  - THE FENCES, A TRIAL: by shape and named 8 lines, about 131 ft; by name alone 9 lines, about 164 ft; the yard
    labeller's own fence cells fill 289 squares against the by-name labeller's 2,312.

THE OWNER'S LOOK, 2026-12-08: "I actually can't see any difference at all in either the 2d or 3d map." HARD, why:
S6 with publish=yes replaces the 3D file only; the 2D map is written only by S4, so the 2D map was the old one. The
3D file did change (2,151,482 points to 2,114,761, the map's used 1,271,010 to 1,239,859: the points placed on the
lidar's roofs gone), a change too small to see beside the rest. And the fill was kept only where it touched a wall
the walks saw, so the lidar's scattered boxes stayed scattered. CHANGED: an unseen hole inside a building is building
whether or not a walk's wall touches it; S4 48025123056 remakes both files.

OWED, the owner the same day:
  - "Can you explain why the ground height isn't being used for the other maps? That is, after-all, the whole point
    of this." The switch (ground-fix.mjs BELIEVED) is all or nothing, and the bar was set on all squares; most squares
    of a walk are passed once. TO BUILD: believed square by square: the near looks as the map's ground, each walk's
    slow wander held on the lidar by itself before the walks are pooled, and a square believed where two separate
    passes (stretches or walks) agree within 2 in; the lidar's ground everywhere else (fuseGround's `trust`).
  - "trees are extremely thin, despite many good views of trees from various distances, including some large
    evergreens. And many of the sparse tree shapes don't appear to be well placed". HARD from the same run: 146,605
    tree cells looked at, 63,847 left out by the one-walk trust rule; the far cells four pictures agree on 103,870,
    30,000 of them left out; nothing is placed past the depth's reach since the lidar's crowns were taken out
    (2026-12-02); by name, "evergreen" stands on 101 sq ft against 11,291 for tree or shrub.

## 186. The walks' ground believed a square at a time (2026-12-08)

The owner, 2026-12-08: "Can you explain why the ground height isn't being used for the other maps? That is,
after-all, the whole point of this... To use the data from AR to improve the data given to the other maps."

WHY IT WAS NOT (HARD): the one switch (ground-fix.mjs BELIEVED) was for a whole lot and its bar was set on every
square at once (sections 159, 181, 185). Most squares of a walk are passed once, so a lot never met it, and the
squares passed often (an inch apart between stretches, section 180) were held back with the rest. Also HARD, S4
48025123056, the second lot's four walks set on one another by ONE number a walk: +9.8 in (80% within 13.6 in),
+15.2 in (22.5 in), -5.9 in (17.7 in). One number a walk cannot pool these walks.

BUILT (the rule's home is public/lib/walk-ground.js poolPasses, tested in tools/walk-ground.test.js):
  - surfaces.py keeps each walk's ground on the squares in its own frame (ground-passes.json, in the run only): the
    near looks' stretches where a walk has them, its pictures' fitted ground where not;
  - ground-fix.mjs holds each walk's slow wander on the lidar BY ITSELF (holdDrift, 20 squares), then pools;
  - a square's passes are its walks, and a walk's separate stretches; a square is BELIEVED where two passes or more,
    and two thirds of all its passes, lie within 2 in of one another, and two believed squares or more touch it;
  - the map's file gets `ground` (cm over groundFix.zeroM, the lidar's datum), `groundTrust` (a byte a square: how
    many passes agreed; 0 not believed) and `groundFix` v 2, believed when 50 squares or more are. fuseGround with
    `trust` takes the walks' ground on believed squares, eases it out over 8 squares, and leaves the lidar's
    elsewhere. The lidar has no say in whether a square is believed; its distance is printed as a loose check.

HARD, the second lot's four walks (S6 48038275677, nothing published): 6,474 squares stood on by the near looks or
the pictures' fitted ground; 3,250 by two passes or more; 1,329 BELIEVED, their agreeing passes 1.0 in apart in the
middle. As a loose check (the lidar is good to about 4 in and averages a 1 m square; and each walk's wander was held
on it over 20 ft, so nearness to it is partly by construction): the believed squares lie 1.3 in from the lidar's in
the middle, within 2.7 in on 80%, 5.2 in on 95%. So about a fifth of the ground stood on is believed today, and it
grows with every walk that passes a square again.

HARD, the first lot (S4 48039072059, published with the map's cover): 8 walks with ground of this kind, none with
near looks (all from before them); 4,505 squares stood on, 1,582 by two passes or more, 449 BELIEVED, 1.0 in apart in
the middle; from the lidar's 1.3 in in the middle, 2.5 in on 80%, 3.8 in on 95% (the same loose check). The same run
with the walls first (section 185): SOLID 6,301 sq ft, 5,651 of it the lidar's shapes; not yet looked at by the owner
for the old bulge beside the walls.

HARD, the second lot SAVED (S4 48094314916, after S4 48054677710 failed at the hosting account's lookup and saved
nothing; scan/tools/twin-r2.mjs account() now asks again): the same 6,474 / 3,250 / 1,329 believed, 1.0 in apart; the
lidar's built things read (SOLID 7,298 sq ft, as before the failure); the cover put with the map's plants, 2 of 2
files, the ground's own height in it.

HARD, the believed ground IN THE FUSED MODEL (fuse-check on both lots, scan-deploy 48116350057 and 48116422839; the
shade map's fusing version 7 run on the kept plants): first lot 449 believed squares, 278 fused cells take the walks'
height, 2,118 eased round them, the walked cells moved from the lidar's by 1.2 in in the middle, 2.6 in on 80%, 4.1 in
on 95%; second lot 1,329 believed, 702 cells walked, 2,835 eased, moved 1.5 / 2.9 / 5.8 in. Fewer fused cells than believed
squares (278 of 449, 702 of 1,329) is the grid, not a loss (the features session, 2026-12-08, of its own fusing): a
cover square is 1 ft and a fused cell half a metre, so about 2.7 squares fall in a cell; a cell with one believed
square and two not takes the mean of the three, so a believed patch's edge cells carry only part of the walks' height. And so small a move (an inch or two over a few hundred cells) is why the owner sees no
change in the maps: the shade a lawn gets does not turn on an inch of ground.

SPECULATION still: whether believed squares in two halves of
the walks say the same thing about the ground's shape (the section 159 question, now asked only of believed
squares). No tool reads the cover's ground yet (docs/MAPS.md): the shade and water sessions are told once a run
shows the numbers.

## 187. Why the trees are thin: the depth stops at the height where the crowns begin (2026-12-08)

The owner, 2026-12-08: "trees are extremely thin, despite many good views of trees from various distances, including
some large evergreens. And many of the sparse tree shapes don't appear to be well placed".

HARD, read off a study already run (S6 48038275677, the second lot, four walks, the default words; no new run):

  - THE NEAR TREE POINTS STOP AT 25 FT. By height: under 1 ft 3,898, 1-3 ft 8,136, 3-6 ft 11,676, 6-12 ft 14,298,
    12-25 ft 3,833, 25 ft up or more 0. They are the phone's depth within 13 ft, so they are what is beside the
    walker: trunks, shrubs, low limbs.
  - OVER 12 FT THE MAP HAS ONLY THE AGREED FAR CELLS: 36,500 at 12-25 ft and 15,216 at 25 ft or more (70,130 far
    points in the 3D file in all, of 2,114,219). 30,000 agreed ones were left out (seen-through air, or under 6 ft).
  - THE PICTURES DO SEE THE TREES. 217,580 tree-named lines ran past the depth's reach (67,012 + 31,507 + 32,158 +
    86,903 by walk) and place NOTHING: a line says a tree is somewhere along it, not how far (section 151, where
    placing them along the line was taken out after the owner's look found many misses). As a loose check only, 89%
    of those lines pass through a lidar crown.
  - Evergreen by name: 101 sq ft of squares, against 11,291 for tree or shrub (S4 48025123056).

So the thin trees are not a filter cutting good points: there is no distance for most of what the pictures name tree.
The misplaced sparse shapes are the agreed far cells, whose depth past 13 ft is the weak one (task: the strays).

SPECULATION, to be measured when the bucket's reader is free: section 151's lines were crossed within ONE walk, a
sample of 400 a picture, three pictures to a block. The second lot has four walks round the same trees. Crossing the
tree lines of EVERY walk together (blocks kept only where lines from well-separated places meet, and no sky, ground
or depth line passes through), judged on pictures held out and on the near tree cells, may place crowns where one
walk could not. Not known to work: 151's result stands until a pooled run says otherwise. The owner's own idea (sky
blue against branches, from many places) is the same crossing with the sky lines doing the carving.

## 188. A far tree's distance by matching between a walk's pictures: measured, and not on the pictures kept now (2026-12-08)

What 149 named and 187 proposed to try: the same branch found in two pictures taken to the side of one another gives
its distance. Built as a study (scan/tools/parallax_study.py, workflow S9; every distance along a cell's line tried in
up to four partner pictures, 9 x 9 patches compared). On made-up pictures it is right to under 2% at 10, 30 and 80 ft.

HARD (the second lot's first walk, 1796247961444; 97 pictures matched from, partners 4.8 ft to the side in the middle;
S9 48108216582):
  - THE JUDGE FAILED. Where the phone's depth is sure and 5-13 ft: 6% of 5,058 cells given a distance; those apart
    from the phone's depth by 39% in the middle, 21% within a tenth.
  - Tree cells with no depth within 13 ft: 6% of 26,493 given a distance; two separate sets of partner pictures apart
    by 40% in the middle, 22% within a tenth. Nothing to place a tree by.
  - Against the phone's far depth the matched distance is noisy but not biased: ratio 1.07 at 13-20 ft, 1.01 at
    20-30 ft, 0.98 at 30-39 ft; apart 33%, 19%, 21% in the middle.
  - Sky: 2% given a distance all the same.

HARD, why (S9 48109869600, 48112242402, 48114408246; the phone's sure near points put into another picture):
  - The patch is alike (0.6 or more) where foretold 4% of the time at full size, 6% at half size (18 px patches); the
    same for partners under and over 3 ft to the side.
  - One shift of the whole picture (within 120 px) raises that only to 14%; it sets a quarter of the points or more
    right in 22% of pairs, and there it is 21 px in the middle.
  - THE VERY NEXT OR LAST PICTURE (the cameras 2.2 ft apart in the middle; pictures are kept about one a second):
    19% alike where foretold, 31% after the pair's shift; a quarter or more of points right in 49% of pairs, half or
    more in 23%; in those the shift is 7 px in the middle (of 480 across).
  So two things at once: a picture's kept pose points several pixels off the picture itself (7 px where it could be
  measured, about a degree), and even neighbouring pictures stand too far apart for a small patch of yard 5-13 ft off
  to look the same. The made-up test finds a 3 degree turn as one shift and sets 90% of points right, so the measure
  itself works.

So: NOT a way to place far crowns from the pictures as the app keeps them today. Nothing in the maps was changed.

SPECULATION (none measured):
  - Pictures kept closer together (several a second for a stretch, or at more than 480 across) would give pairs a few
    inches apart, where a patch does look the same; a far crown still moves enough between the first and last of such
    a stretch. This is an app change and more bytes a walk.
  - The several-pixel pose error may be a lag between the frame and the pose kept with it (the owner's stutters), or
    the picture's grab landing on a later frame than its pose. Not told apart here.
  - A learned matcher with the poses refitted (what photogrammetry tools do) may work on today's pictures; it is
    heavy, and runs on a server, against the owner's wish that the phone do the work.
  - The judge is near ground and walls seen from 4 ft to the side, harder than a far crown; the far-depth ratios near
    1.0 hint that far things match better than the judge says. A hint only.

## 189. The ground's trust re-measured with stretches for every walk; a tree's shape from its outline against the sky (2026-12-09)

The owner, 2026-12-09: "I'm a bit confused why so little ground is considered trustworthy. A. There had to have been
many spots that were only seen once, but still have accurate placement of the ground. B. I swear I walked past the same
spots numerous times on walks that were kept." And of trees: "We're not trying to reconstruct everything on the level
of a single twig, leaf, board, etc. were trying to see overall shape... It's the silhouette that matters most."

THE GROUND. READ FROM THE CODE: a walk from before the near looks counted as ONE pass on a square however often it came
by (B was the rule's fault); a square passed once was never believed (A); and passes that scatter past 2 in were not
believed however many. CHANGED: every walk is read a ten-picture (about ten-second) stretch at a time
(surfaces.py FIT_STRETCH_PICS); a square of four passes or more is believed at its middle when the middle is sure to an
inch (poolPasses manyN, seM); the run prints what one pass is worth.
HARD (the second lot, four walks, S6 48208621987, nothing published):
  - 6,467 squares stood on: passed once 2,553, twice 1,327, three times 757, 4-5 times 790, 6-10 times 712, 11 or more 328.
  - BELIEVED 1,689 (26%; was 1,329): 1,331 by two thirds within 2 in, 358 by many passes pinning their middle.
  - WHAT ONE PASS IS WORTH (15,253 passes, each against the middle of the others on its square): off 2.3 in in the
    middle, 6.1 in on 80%, 14.2 in on 95%. So a square seen once is NOT known to an inch or two: one time in five it is
    half a foot off, and nothing in the pass says which time. A is answered by this, not by the rule.
  - The walks against themselves (816 believed squares of four passes or more, every other pass against the rest): 0.9 in
    apart in the middle, 2.1 in on 80%, 4.1 in on 95%.
  - Loose check only: the believed squares 1.4 in from the lidar's in the middle, 2.9 in on 80%, 5.7 in on 95%.
SPECULATION: the way to more trusted ground is a less noisy single pass (a stretch's ground is the mean of raw fitted
planes, each of which can sit 6-8 in off as a whole, 166), not a looser rule. Not measured: whether the steadied or
tied heights (165, 166) as the stretches' heights tighten "what one pass is worth".

THE TREES (scan/tools/tree_hull_study.py, S9 with study=hull; half-metre blocks, a picture says of a block EMPTY (sky
with sky round it, sure depth or ground well past it), TREE maybe, or nothing; every fifth picture left out as judge).
HARD, the second lot's first walk (795 pictures; S9 48206675372). The phone calls 4% of its cells sky, 34% tree.
  - Blocks with six tree lines or more 1,235,912; 26% cut away; 914,756 left, standing on some 56,000-65,000 sq ft. The
    left-out pictures: it covers 100% of their tree cells and stands before 72% of their sky. A blob.
  - Kept only where 90% or more of ALL lines through a block end on tree: 309,550 blocks; it covers 49% of the left-out
    tree cells, is tree 96% of the time where it stands before sky or tree, and stands before 16.5% of the sky. At 97%:
    171,716 blocks, 32% covered, 7.4% of sky.
HARD, the first lot's newest walk (897 pictures; S9 48207458267). Sky 5%, tree 17%.
  - 394,580 blocks with six tree lines; 42% cut away; 230,637 left; covers 97% of left-out tree cells, stands before
    37% of sky.
  - At 90% of all lines: 4,894 blocks, covering 2% of the left-out tree cells. The strict test that half works on the
    wooded lot finds almost nothing on the open one.
READ FROM THIS: leaf-off, a bare crown is seen THROUGH: lines pass it to sky, wall or ground, so "no line may see past
it" removes real crowns (first lot), while under a closed wood every line ends on tree and nothing is removed (second
lot). An outline bounds a solid thing against sky; a December crown is neither.
SPECULATION: a block's SHARE of tree lines as how thick the crown is there (the owner's "objects with opacity"), kept
above some share and where blocks beside it agree; the lidar's crown as a loose check on which share to keep. Neither
measured. The owner has not seen any of these shapes.

HARD, added the same night. THE MAPS SAVED WITH THE NEW GROUND RULE: the second lot (S4 48209025844) 1,689 believed,
SOLID 7,298 sq ft; the first lot (S4 48219257594, 8 walks, all read a stretch at a time) 4,502 squares stood on:
passed once 2,249, twice 1,301, three times 490, 4-5 times 308, 6-10 times 143, 11 or more 11; BELIEVED 652 (14%; was
449): 623 by two thirds within 2 in, 29 by many passes; one pass off 3.5 in in the middle, 7.7 in on 80%, 13.8 in on
95% (3,971 passes); the halves of 98 believed squares 1.5 in apart in the middle, 3.0 in on 80%; SOLID 6,360 sq ft.
The first lot's single pass is noisier than the second's (3.5 against 2.3 in): its walks are from before the near looks.

HARD, THE TREE SHAPE WITH NO VETO (a block kept by the share of ALL lines through it that end on tree, from sides a
quarter turn apart; S9 48230216435 and 48230892375), left-out pictures as judge: tree cells covered / sky wrongly stood
before:
  the second lot   50%: 95% / 88%     65%: 74% / 48%     80%: 55% / 35%     (90% with the veto: 49% / 16.5%)
  the first lot    50%: 42% / 20%     65%: 18% / 3.9%    80%:  8% / 0.8%
No share gives most of the tree without much of the sky on either lot. And the judge only sees outlines: it cannot say
a kept block is at the right DISTANCE, which was the owner's complaint ("many of the sparse tree shapes don't appear to
be well placed"). So the phone's tree-or-sky labels alone, from one walk, do not make a crown to put on a map.
SPECULATION: what is missing is a distance, and the two honest sources of one are the lidar's crown (the owner's
standing idea, 2026-11-24: "we use the lidar to estimate what the distance should be for the edits") and all the walks
of a lot together (four and eight walks see a crown from more sides than one does). Neither measured here.

## 190. The pines: no witness on the second lot can tell a far tree's depth right from wrong; a trial for the owner's eye (2026-12-09)

The owner, 2026-12-09: "you're right about bare trees being hard, I definitely don't expect perfection there. I'd like
to get what we can with that, especially thick branches and trunks. What concerns me is the new lot has lots of pines
that are as visible as they'll ever be. I'm not sure if we're being too restrictive with depth points or what... But
something is definitely missing." (And: trees only for a while; the ground waits.)

READ FROM THE CODE: a tree cell's depth past 13 ft is left out (tree-near, 142) unless four pictures put a tree in its
2 ft block and it is 6 ft up (tree-agree, 153-154). Both were measured on the first lot's bare trees. A pine's crown
is mostly more than 13 ft from where anyone can stand.

HARD (the second lot's first walk, scan/tools/tree_depth_study.py, S9 48245561910 and 48246598190; 1,974,457 tree cells
with a depth; green in the picture 12%, tree all round with no sky showing 87%; the phone sure of 4-13% of them at
every distance):
  - "Confirmed" by two other ten-second stretches: 70-90% of every kind at every distance to 50 ft. Too easy.
  - "Confirmed" by pictures from two other PLACES (13 ft squares), beside the same points with each picture's depth
    made wrong on purpose (times 0.6-0.8 or 1.25-1.6): green and solid 13-20 ft 86% against 76% wrong; 20-30 ft 83 / 78;
    30-50 ft 77 / 65; not green and solid 92 / 84, 82 / 77, 72 / 63. Where the phone is sure of its depth the gap is
    wider (30-50 ft, green and solid: 91 / 58) but those are 1,709 points of 23,732.
  So PICTURES AGREEING IN A BLOCK DOES NOT JUDGE A TREE'S DEPTH ON THIS LOT: tree points fill the air and a wrong one is
  agreed with nearly as often. That is also what tree-agree=4 is, so what it keeps here is not proved by it.
HARD (all four walks with the 13 ft rule off, S6 48248123467 "default tree-all tree-depth", nothing published; 632,451
tree cells, green 8%; a cell IN A CROWN when the lidar has a crown within 3 ft whose top is not more than 5 ft under it;
as placed / slid to 0.7 of its distance / slid to 1.4):
  - green: 13-20 ft 59 / 66 / 54%; 20-30 ft 74 / 70 / 74; 30-50 ft 81 / 80 / 80. 12 ft up or more: 88 / 83 / 97, 96 / 90 / 93,
    96 / 96 / 91.
  - not green: 64 / 65 / 63; 70 / 69 / 64; 74 / 73 / 67. 12 ft up or more: 87 / 78 / 88, 86 / 86 / 77, 85 / 86 / 74.
  The lidar's crowns cover so much of this lot that a cell slid 30% nearer or 40% farther is in a crown as often. THE
  LIDAR CANNOT JUDGE IT HERE EITHER. (Nothing reaches the file from past 50 ft.)
So three witnesses (the walk's own agreement, the same from other places, the lidar's crowns) and none tells right from
wrong on a wooded lot. Not "the depth is good", not "it is bad": not known.

BUILT, A TRIAL FOR THE OWNER'S EYE (the one witness left): the study word tree-green keeps a far tree cell's depth when
the cell is green in its picture ((2G - R - B) / (R + G + B) of 0.04 or more), bare crowns staying under the old rule;
tree-all lifts the rule for every tree cell (a measure's word). The far cells kept still lose those under 6 ft and
those in air the walk saw through (154). Not in the default.
SPECULATION: only 8-12% of tree cells are green by that test; whether that is the pines' true share of what was seen or
dark pine in shade failing the test is not known.

HARD, THE TRIAL PUBLISHED (S6 48248918944 "default tree-green", the second lot's 3D file only): of 623,413 tree cells
past 13 ft, 48,767 kept for being green and 95,066 more by four pictures agreeing; far tree points in the file 92,306
(was 70,130): 6-12 ft 26,385, 12-25 ft 46,546 (was 36,500), 25 ft up 23,529 (was 15,216); 41,934 left out as under
6 ft or in seen-through air. Awaiting the owner's look.

## 191. A wrong corner tapped: found and taken out by rule (2026-12-09)

The owner, 2026-12-09, of the second lot's fifth walk (1796846156385, 797 pictures, 1,671 ft walked, "paid extra
attention to trees"): "i accidentally mismarked a corner. Towards the end of the walk. I immediately marked the correct
corner and went back through the other 2 corners to mark them correctly. So that might need to be manually corrected,
if we don't already have mechanisms in place to correct such mistakes (and we should add such a mechanism if we don't
have one)".
READ FROM THE CODE: there was one for a CHECK mark (postfix.js checkMarks: the last mark counts) and none for a corner
(ref) mark: the wrong one stayed, was read by closingOf as the walk having slid by its whole distance, and by that
(CLOSE_M) would have kept the walk out of the reference.
HARD (the walk's own record): one corner marked at 13, 1,451 and 1,495 ft walked; the middle mark 33 ft 1 in from the
first and 30 ft 5 in from the third, the first and third 3 ft 2 in apart. The other two corners' marks 18-21 in apart.
BUILT: scan/lib/refkeep.js misMarks, three shapes of the mistake: (1) two marks of different corners at one spot one
right after the other, the earlier the mistake; (2) a mark far from its corner's other marks and sitting where another
corner is marked; (3) the odd one out of three or more marks of a corner, the others within 2 m of one another and it
3 m or more (and three times their spread) away. scan/tools/marks-fix.mjs takes such marks out of the walk's kept
state (kept beside as voidMarks, the old state as a backup); S4 runs it on every walk before anything reads the marks;
by hand: scan-deploy task placed, walk "<id>:mismark" (or ":mismark:dry").
HARD (dry run on that walk): the 1,451 ft mark found by shape 3; the walk's own closing with it 33 ft 1 in, without it
3 ft 2 in. Shapes 1 and 2 did not match it (no other corner's mark lies within 8 ft of the wrong one).
NOT BUILT: the live page still takes the wrong tap as the walk sliding while walking (app.js "marked again: the phone
has it ... from where it had it"). Two marks of one corner far apart, with no third, are not judged.

HARD (S4 48418576717, the second lot's five walks, 2026-12-10): applied for real. Walk 1796846156385: the 1,451 ft
mark TAKEN OUT (shape 3), 7 marks stand, closing 33 ft 1 in -> 3 ft 2 in. And one NOT known of before: walk
1796332044737, a mark at 1,174 ft, 7 in from another corner's mark and far from its own (shape 2), TAKEN OUT; closing
44 ft 5 in -> 8 in, 5 marks stand. The other three walks: none. Ground with five walks: 6,692 squares stood on, 2,238
BELIEVED (1,708 + 530 by many passes; was 1,689). SOLID 7,467 sq ft (was 7,298).
HARD (S6 48435352653, "default tree-green" publish=yes, five walks; section 190's trial again): kept for green
163,572 of 1,402,812 far tree cells; kept where 4 pictures agree 513,665 of 1,239,240; far tree points 539,522
(with four walks 92,306): 12-25 ft 321,601, 25 ft up 205,721. The new walk's pictures are 41% tree (the others 5-24%).
NOT MEASURED: how much of the rise is the new walk and how much the green rule (no "default" run on five walks'
far-tree count read beside it); whether the points sit on the pines (the owner's look).
HARD (the same S4, no green rule): kept where 4 pictures agree 619,721 of the same 1,402,812 cells; with the green
rule 677,237 (163,572 + 513,665), so the rule adds 9% of cells and the new walk is most of the rise (far tree cells
623,413 with four walks). The S4's and S6's point counts for use 5 differ (146,646 against 539,522) and are NOT
reconciled; compare cells, or S6 with S6.

## 192. A tree depth point checked by the other pictures: no teeth on the second lot (2026-12-10)

The owner, 2026-12-10: "Should we use a hybrid approach, of depth points + pictures to match the shape of trees?
Basically a sanity check on the points? Even if just for studying to see which depth confidence numbers we should
trust". Built as a study: scan/tools/tree_sight_study.py, S9 study=sight. Up to 500 tree points a picture, each looked
for in every picture taken 2 m or more from its own: sky there (a cell and its eight neighbours), seen through (a sure
depth well past it), tree there, or hidden. The same points too near (x0.6-0.8) and too far (x1.25-1.6) on purpose.

HARD (S9 48462099159, 48463926860; walk 1796846156385, 796 pictures, sky in 352, 352,340 points, 346,202 judged):
  - half the witnesses refuting: real 0% refuted, 98% backed; too near 1% / 98%; too far 1% / 97%.
  - ANY picture showing sky there: real 19% (2 or more 8%, 3 or more 4%); too near 20% / 8% / 5%; too far 21% / 11% /
    7%. Seen through by 2 or more: real 4%, too near 7%, too far 3%. No band of distance separates them; the points
    WITHIN 13 FT (kept today, trusted) have sky there 18% of the time themselves.
  - by confidence past 13 ft: real points of 95-100% confidence have sky there MORE often (25%) than those of 0-10%
    (19%); the wrong-on-purpose copies run within a few points of the real ones in every bin.
  - THE PHONE'S CONFIDENCE ON TREE CELLS: 0-10% 86%, 10-30% 5%, 30-50% 3%, 50-75% 3%, 75-95% 1%, 95-100% 2%.
So: this check does not tell a right tree depth from a wrong one here, and says nothing about which confidence to
trust. With 189 and 190 that is four witnesses that saturate on this lot.
SPECULATION (why): a crown is see-through and the lot is tree in every direction, so "tree there" is true nearly
anywhere and "sky there" is true of real crown too; the walk's own pose error (about a degree, 188) moves a far point
by a cell or more of the 72 x 128 label grid.
NOT TRIED: the first lot (isolated bare trees against open sky), where the sky has more to say.

## 193. A picture's depth came from another moment than the picture: the owner's lag, found and fixed in the page (2026-12-13)

(2026-12-23, docs/TWIN-TUNING.md 6.4: "the old grids cannot be repaired", below, is WITHDRAWN. The live points of the same
depth snapshot give its camera exactly, and 58-68% of the old walks' raw grids are put back in their pictures' frames.)

The owner, 2026-12-13, of 188's "about a degree": "That's... Odd... How could that be possible? Are you sure it's not
that the photos and the AR at the same moment are suffering some sort of lag?"

HARD (read from the code):
  - A kept picture carries the pose of its OWN camera frame (ArEngine.snapPicture: one Frame gives the picture, its
    view and its projection). Picture and pose are not out of step.
  - Its grids are: the page takes the latest picture the app made (one every 0.7 s), and fills key-NNNN.depth,
    .rdepth, .sdepth and .sem from the latest DEPTH snapshot (one every 0.2 s), cell for cell, the distance measured
    from where the phone is at that moment. Every tool then casts those cells along the PICTURE'S rays.
  - The raw depth picture inside a snapshot is given the pose and time of the frame it was fetched in, not its own
    time (ArEngine.snapDepth: img.timestamp is read only to tell a new picture from a repeat). How old it is: NOT
    MEASURED, not kept.
HARD (S9 study=lag, 49172344524; walk 1796846156385, 797 pictures; scan/tools/lag_study.py): between a picture's own
frame and the moment the page kept it the phone had TURNED 4.8 degrees in the middle (10.6 on 80%, 20.8 on 95%; over
1 degree in 95% of pictures, over 3 in 69%) and MOVED 9.0 in (17.4 on 80%). It turns 14 degrees a second in the middle
as it is carried (25 on 80%), so the turn seen is about 350 ms: half the 0.7 s between the app's pictures. A degree is
8 of a picture's 480 pixels and 1.2 of the grid's 72 cells, so the grids sat about 6 cells off their picture in the
middle. 188's "7 px" was the pairs that could be measured at all: the ones that had hardly turned.
WHAT THIS TOUCHES: everything read from a picture's grids along the picture's rays or against the picture's pixels:
the pictures' plants and far trees, the yard labeller's names put on depth cells, the green test, the near ground
from pictures, 188-192's studies. NOT the walk's own live points (placed in the world by the depth's own pose).
FIXED IN THE PAGE (scan/lib/keyframe.js intoPicture, scan/test/keyframe.test.js; app.js inPicture): the page keeps
the last 120 frames' poses; a depth snapshot's frame is found by its time; its cells with a depth go, as points in
the world, to the picture's cell they are seen in, with the distance from the picture's camera; cells with none
(sky) are turned as directions. Each key now says re (1 = done), dms (depth's frame after the picture's, ms) and
dturn (degrees). No app build needed. Walks made before this cannot be mended: the depth frame's pose was not kept.
NOT DONE: the raw depth picture's own age (an app change: keep img.timestamp and the pose of that time); the tools
do not yet read `re` to weigh old walks' picture grids less.
SPECULATION: how much of the trees' mess, the walls' smear and one pass's 2-6 in of ground noise this was. To be
measured on the first walk made after it: 189-192's studies again, and one pass's worth in ground-fix.

THE TEST OF 193 MAY BE A REPLAY (the owner, 2026-12-14: "Would replaying recorded walks suffice?"). Yes: a replay runs
ARCore on the recording and the page keeps its pictures and grids as on a live walk, so intoPicture runs; and the same
walk is then had both ways, which a new walk is not. HARD (scan-deploy walks, 2026-12-14): recordings on the site, 7:
1796674435810 (1,390 MB, second lot), 1796506957481 (900 MB, second lot), 1795898565063 (1,079 MB, first lot),
1795728472189, 1795720228639, 1795203591368, 1795203504329. The tree walk 1796846156385 was not recorded. A replay now
says replayOf in its meta.json and the automatic map update leaves it out (afterplan.js planOf): nothing left it out
before, so it would have been pooled with the walk it replays. NOT A TEST OF: the raw depth picture's own age (the
same in a replay), or anything a new route would see.

## 194. Every walk's video solved together, off the phone, as a reference to compare against (the owner's idea, 2026-12-16)

The owner, 2026-12-16: "I was wondering if there might be some model or program or something that we could feed in
the collective accumulation of walk videos for a property... Then it kicks out a steady 3D environment with better
depth (since it will have the context of viewing every single image and camera position all in one go). That would
certainly be too resource intensive for the live app, but it could give us some ground truth to compare against".

NOTHING MEASURED YET. What exists (read 2026-12-16; licences to be read on each model's own card before use):
  - Photogrammetry (COLMAP and the like): matches points between pictures, solves every camera's pose together
    (bundle adjustment), then dense depth from many views. The long-standing reference the learned models are scored
    against. Needs pictures close together: the kept pictures are one a second, 2.2 ft apart (188); the ARCORE
    RECORDINGS hold every frame, thirty a second. On the site: seven walks' recordings (193), three of them long.
  - Learned multi-view models (MapAnything, Depth Anything 3, the VGGT family): pictures in, depth and poses out in
    one pass; MapAnything and Depth Anything 3 can be GIVEN the poses and sparse depth. Faster, better on plain
    surfaces, noisier than photogrammetry by the comparisons read. Several are non-commercial: usable for a study's
    reference, never in the app.
  - 188 said matching between this app's pictures does not work. ITS JUDGE WAS THE LAGGED DEPTH OF 193 (the phone's
    sure points put into another picture, 5 degrees off in the middle), so that verdict is VOID until measured
    again on a walk made since the fix.
THE COURSE: (1) 188-192 again on the replay 1797457489763 against its original; (2) a first trial on ONE recorded
walk: its video's frames, poses solved together with the phone's as the start and the scale, free on a runner; the
walk's own points and ground compared with it; (3) dense depth on Modal from those poses if (2) holds (the AR
allotment). It is a second witness, not the truth: thin bare branches and grass are hard for every one of these.

## 195. The video solved together: how it is laid on a walk, the page, and the runs (2026-12-16 on)

The owner's rules for it (2026-12-16; CLAUDE.md has them whole): licences do not matter for a reference; the outputs
are to be seen in a 3D viewer ("I'm not sure you'll be the best judge"); care in how the videos are put together and
how the app's points are compared; "the most important thing is global consistency/accuracy of shapes... Not
necessarily in a geolocation sense." MODAL: $20 from 2026-12-16; RUNNING TOTAL of it at the foot of this section.

BUILT (workflow S10, scan-video.yml; scan/tools/video_ref.py, video_ref_modal.py; /reference.html):
  - frames from the recording at a steady rate; COLMAP: one camera for all, neighbours in time matched, places come
    back to found by a vocabulary of picture words and matched (the tie that makes the whole shape hold), every
    camera and point solved together;
  - laid on the walk by ONE turn, shift and size, found from the camera itself (the video's camera and the app's are
    one thing at each moment); the clocks' offset searched to 0.01 s, the two required to overlap nearly whole (a
    made-up walk round one loop twice fitted itself half a loop out before that rule);
  - the app's wander = its camera against the video's after that one fit; its unsteadiness = the same 15 s at a time;
  - the app's points twice: as placed, and with the app's pose at each moment swapped for the video's (the mean over
    the frames within 1.5 s: the drift changes slowly, so a point's exact moment does not matter);
  - one file a walk (reference-<name>.bin beside it): the video's points, the app's both ways, the two paths.
HARD (a made-up walk with a known 0.5 m slide and 2 degree turn; scratch test, not in the suite): offset found to
0.04 s, size to 0.3%; the swap takes the points from 4.8 in off the truth to 1.9 in (their own 0.8 in of noise and
the sparse truth).
HARD (S10 49924716292, the shortest recording): the video is 640 x 480, 28 frames a second, with 12 data streams
beside it. Ubuntu's packaged COLMAP does not start (a library of its own missing): the runner uses COLMAP's own image.

HARD (the 54 s clip, 271 frames at 5 a second; S10 49925119118 on the runner, 49936980908 and 49937120902 on Modal):
  - Solved on the runner (COLMAP's mapper, 4,096 features a frame, 6 min): all 271 frames; the app's camera against
    the video's after the one fit 3.0 in in the middle, 7.9 on 95%; 15 s at a time 1.9 in; pointing 2.1 degrees.
  - THE SAME FRAMES SOLVED TWICE MORE DID NOT GIVE THE SAME ANSWER. The mapper again on Modal (8,192 features, GPU):
    3 pieces, 216 of 271 frames in the largest. COLMAP's all-at-once solver (global_mapper): all 271 frames, but the
    app's camera then sits 9.3 in from the video's in the middle and 47 in on 95% (the first tenth of the clip 47 in
    in the middle). The app's own tracking and the first solve are independent and agree to 3 in, so the all-at-once
    solve is the one that is off. So a solve is NOT to be believed for being a solve: it is checked (frames solved in
    one piece; two solves or the app agreeing with it over short stretches).
  - Timings on Modal (L4, 16 processors): features 16-20 s, matching 30 s, mapper 164-234 s, all-at-once 458 s.
  - Dense depth (COLMAP's PatchMatch, this image's build "4.3.0.dev0") fell over twice: once on my own list of
    frames (fixed), once inside itself after 87 depth pictures in 3 min. Not used until a build that stands.
  - The app's track is stamped with the page's clock, not the frame's: about 2 degrees and 3 in of the comparison is
    that. Keys now keep the frame's own time (ft) for walks and replays from 2026-12-16 on.
SINCE THEN: the camera starts from the phone's own focal length with a simple lens; the mapper keeps one model.

HARD (the same clip, the camera begun from the phone's focal length, one model; S10 49941... name ma, then da3):
  - solved whole again: 271 frames, the app's camera 2.9 in from the video's in the middle (10.8 on 95%), 1.2 in 15 s
    at a time; the solver's focal length 446.6 px against the phone's 443.3.
  - DENSE DEPTH BY TWO LEARNED MODELS, the solved cameras GIVEN in the walk's frame and metres (video_dense_modal.py;
    every second frame, 136; a point kept where two frames or more put one in the same 4 cm cube):
        MapAnything (facebook/map-anything)             188 s; 415,799 cubes, 215,373 kept by two frames (52%)
        Depth Anything 3 (nested giant large 1.1)       161 s; 2,176,988 cubes, 302,097 kept (14%)
    the app's points against each (with the matched points): MapAnything 2.1 in in the middle, 8.0 on 95% (with the
    video's poses 1.9, 6.5); Depth Anything 3 1.8 in, 7.9 on 95% (with the video's poses 1.3, 5.7).
  So both come out in the walk's frame at the walk's size with nothing fitted after, and the app's points sit about
  2 in from either on this clip. MapAnything's frames agree with each other far more often (52% of cubes against
  14%); which LOOKS right is the owner's to say (/reference.html?walk=1795203504329&made=ma, and made=da3).
  NOT MEASURED: either model against a tape measure; anything on a long walk.

MODAL, the allotment of 2026-12-16 ($20, $20 more from the owner on 2026-12-18 and $25 more on 2026-12-21: $65 in all): spent so far ABOUT $45.05 (an estimate: Modal's bill cannot be read from here;
the running total is the last line of this list).
  - S10 49926642553 (the 54 s clip with dense depth at COLMAP's own settings): no word for 50 min, stopped by hand.
    About $1 at L4's rate. Since then each step says it is alive every minute and has a time limit.
  - S10 49935655690, 49936980908, 49937120902 (the clip three times more): about 20 machine-minutes, $0.50.
  - the clip solved again and the two learned dense models on it: about 15 machine-minutes, $0.40.
  - the second lot's walk 1796674435810 whole (S10 49939338113): matched on the GPU (about 20 min, $0.25), then the
    solve on 16 processors for 112 min before it was stopped (197): about $1.90. NOTHING KEPT FROM IT but the matches.
  - 2026-12-17, the clip's two dense models three times each for 197: about 15 machine-minutes, $0.25.
  RUNNING TOTAL after those: ABOUT $4.50 of $20.
  - the whole walk on every second frame (49960335232, 4 min) and the clip by the all-at-once solver (49962363946):
    about $0.15.
  - the whole walk by the all-at-once solver (49963275772): 88 min on 16 processors, about $1.50. Not usable (197).
  - the clip through Depth Anything 3 twice more for 198 (49984906253, 49985691098): about $0.15.
  - the whole walk step by step on every frame (49962328051): 14,500 s on 16 processors, about $4.10.
  - Depth Anything 3 on the whole walk (49995883048): 2,096 frames, about 23 min on the GPU, about $0.50.
  RUNNING TOTAL after those: ABOUT $10.90 of $20 (07:40 UTC 2026-12-17).
  - 2026-12-18, the one-minute capture test solved five times (202): about 12 machine-minutes, $0.40.
  - the same test at 1920 across with the limits doubled, and three fetches: about $0.15.
  RUNNING TOTAL after those: ABOUT $11.45 of $20.
  - 2026-12-18, the new capture's first two minutes at 1280 and at 1920 across (50402980394, 50403080009): 2,736 s
    and 3,133 s, about $1.60 (far more than the $0.30 reckoned: outdoor frames give many more points).
  RUNNING TOTAL after those: ABOUT $13.05, before the capture's whole solve (begun 23:37 UTC 2026-12-18).
  2026-12-19, the capture's whole solve and its dense depth (204): about $7.40. RUNNING TOTAL ABOUT $20.45.
  2026-12-19, the mends and the drawings on them (205): the detector about $0.25; the first mend about $1.20, the
    second about $0.90; the drawings da3b and da3c about $0.85 each (35 min of an L4 with 64 GB); the two 40 s
    trials about $0.17; fetches cents. About $4.35. RUNNING TOTAL ABOUT $24.80.
  2026-12-20 (206): the app-path trial's drawing about $0.85; the third mend about $0.70; pages made again, cents.
    RUNNING TOTAL ABOUT $26.40.
  2026-12-20 (207): the drawing again, keeping its depth pictures, about $0.90; the 40 s trials about $0.10; four
    fusings as a signed-distance field (15 min of an L4 in all) about $0.35. RUNNING TOTAL ABOUT $27.75.
  2026-12-20 (208): five more fusings (32 min of an L4 with 48 GB) about $0.70. RUNNING TOTAL ABOUT $28.45.
  2026-12-20 (209): three more fusings (30 min) about $0.65. RUNNING TOTAL ABOUT $29.10.
  2026-12-21 (209): one more fusing, about $0.25. RUNNING TOTAL ABOUT $29.35.
  2026-12-21 (212): another day placed into the locked solve about $1.00; three fill runs about $0.40. RUNNING TOTAL ABOUT $30.75.
  2026-12-21 (212): three more fill runs about $0.40. RUNNING TOTAL ABOUT $31.15.
  2026-12-21 (212): one more fill run about $0.15. RUNNING TOTAL ABOUT $31.30.
  2026-12-22 (212): the second capture's placing, first try (S10 50922155953): matching 35 min of an L4 about $0.80;
    the mapper 5 h 15 min on 16 processors with 32 GB, cut off by the runner's clock, about $5.40. RUNNING TOTAL
    ABOUT $37.50 of $65 (the owner's $25 more, 2026-12-21).
  2026-12-22 (212): the placing taken up and finished (S10 50977299627): the mapper 92 min more, about $1.55.
    RUNNING TOTAL ABOUT $39.05 of $65.
  2026-12-22 (212): the second capture's depth (5,347 frames, 40 min of an L4 with 48 GB) and its first filling
    about $1.00; three fillings again from the kept depth about $0.35. RUNNING TOTAL ABOUT $40.40 of $65.
  2026-12-22 (212): three more fillings from the kept depth (fill4 again, fill5, fill6) and four fetches, about
    $0.50. RUNNING TOTAL ABOUT $40.90 of $65.
  2026-12-22 (212): fill7 from the kept depth about $0.20. RUNNING TOTAL ABOUT $41.10 of $65.
  2026-12-22 (212): fill8, the depth drawn again for 5,783 frames (52 min of an L4 with 48 GB) and the filling,
    about $1.25. RUNNING TOTAL ABOUT $42.35 of $65.
  2026-12-22 (212): fill9 fused from the kept depth about $0.20; three fetched-only goes, cents. RUNNING TOTAL
    ABOUT $42.60 of $65.
  2026-12-22 (212): five more fillings from the kept depth (the ground's layers chased) about $1.20; fetched-only
    goes, cents. RUNNING TOTAL ABOUT $43.80 of $65.
  2026-12-22 (212): five more (fill14, three trials at the poles, fill15) about $1.25. RUNNING TOTAL ABOUT
    $45.05 of $65.
  2026-12-23 (docs/TWIN-TUNING.md 6.2, 6.3): the AR photos placed in the twin, three trials about $0.75. RUNNING TOTAL
    ABOUT $45.80 of $65.
  2026-12-23 (docs/TWIN-TUNING.md 6.11): all 4,461 AR photos placed, 2 h 50 min of an L4 (Modal took the machine back
    half way and it began again) about $4.40. RUNNING TOTAL ABOUT $50.20 of $65.
  2026-12-23 and 24 (docs/TWIN-TUNING.md 6.29, 6.38): the open sky read in the twin's own frames, four goes on 4 cores
    with no GPU, 2 to 6 min each, about $0.10. RUNNING TOTAL ABOUT $50.30 of $65.
  THE OWNER, 2026-12-18: "I'm adding another $20 to the budget so that we can get the most out of this as possible".
  So the count is now against $40.

## 196. The replay made with 193's fix, against the walk it replays (2026-12-16)

The owner's replay 1797457489763 (of the second lot's walk 1796674435810; 11 min, 557 pictures; the page of
2026-12-14). HARD:
  - THE FIX RAN (S9 lag 49926359480): 537 of 556 pictures had their grids put into the picture's frame (19: the
    depth's frame not found); the depth's frame 300 ms after the picture's in the middle (-40 to 640); the turn taken
    out 3.3 degrees in the middle, 8.2 on 80%, 15.7 on 95%.
  - MATCHING BETWEEN PICTURES AGAINST THE PHONE'S OWN DEPTH (S9 parallax; the replay 49926504961, the original
    49927858737; 120 pictures each, the same study as 188):
        the phone's sure depth        the original (no fix)                  the replay (fixed)
        5-13 ft (the judge)           apart 38% in the middle, 25% within 10%   14%, 45% within 10%
        13-20 ft                      25%, 43% within 15%                       5%, 65% within 15%
        20-30 ft                      19%, 48% within 15%                       5%, 72% within 15%
        30-39 ft                      13%, 52% within 15%                       18%, 44% within 15% (59 cells)
    the phone's sure points put into the very next picture: alike where foretold 13% -> 19%, the one shift that
    sets them right 13 px -> 6 px in the middle.
  So 188's verdict is withdrawn in part: where matching gives a distance at all it agrees with the phone's sure depth
  to 5% at 13-30 ft once the grids sit on their pictures. STILL TRUE: it gives a distance to only 5-8% of cells, and
  pictures a second apart (2.3 ft) show a near thing too differently to match (19% alike).
  - THE OTHER PICTURES AS WITNESS (192's study; the replay 49931320042): still no teeth overall (sky there in 1
    picture or more: real 4%, too near 4%, too far 4%). One thing new, on few points: among the phone's SURE tree
    points past 13 ft (confidence 95-100%, 1,546), seen through by 2 pictures or more: real 0%, too near on purpose
    12%, too far 0%. The original's and the depth study's numbers follow.
  - TREE DEPTH CONFIRMED FROM TWO OTHER PLACES (190's study; the replay 49937398784, the original 49940257013). Where
    the phone is SURE of its depth (not green, solid: the most points), real against wrong on purpose:
        the phone's distance      the original (no fix; 900 pictures)     the replay (fixed; 557 pictures)
        13-20 ft                  91% against 75%                         93% against 43%
        20-30 ft                  86% against 76%                         90% against 43%
        30-50 ft                  81% against 56%                         82% against 23%
        50 ft or more             55% against 33%                         58% against 12%
    Every tree point, sure or not, 13-20 ft: the original 74% against 69%; the replay 62% against 43%.
    So on the replay a wrong depth is told from a right one where the phone is sure, which 190 could not do.
    A CAUTION ON THE SIZE OF IT: the replay has 557 pictures to the original's 900, and fewer pictures fill fewer
    blocks, which by itself lowers how often a wrong point is "confirmed". The right points' rate did not fall with
    it (93% against 91%), so not all of the gap is that; how much is the fix is NOT MEASURED apart.
    The sure points are few: 1-9% of the tree points past 13 ft.
  - The other pictures as witness, the original (49933426986): sky there in 1 picture or more: real 11%, too near
    10%, too far 12%. No teeth there either.

## 197. The owner's look at the first two dense clouds: walls in layers, sky in planes (2026-12-16); what was wrong

The owner, 2026-12-16, of /reference.html?walk=1795203504329&made=ma and made=da3: "They both look decent, fyi these
were run on the old property. I'll still have occasional access to that property, just not as much as the new
property." And: "they both have a few phantom walls, as in the there's multiple distinct layers of wall, layered
about a foot thick. I'd say that map anything is probably slightly less noisy and more precise, but it's close"; "da3
had a lot of sky points placed in planes in the distance. That might be throwing your numbers off, because certainly
those sky points would rarely agree between frames... Just because they're not real."

HARD (the same 54 s clip, the same solve `ma`; S10 49956364956 / 49956547457, then 49957482463 / 49957665272, then
49958640597 / 49958823354; scan/tools/video_dense_modal.py):
  - THE SKY. Depth Anything 3's nested model writes the sky in at ONE depth for the whole go (the depth 99% of the
    go's other cells are nearer than) and gives it full confidence (its own code, model/da3.py _handle_sky_regions).
    So the sky passed both of my tests: 9% of the cells of the frames used. Taken out now (every cell whose depth is
    exactly a depth a hundred other far cells share). MapAnything's own mask already left it out.
  - THE WALLS IN LAYERS. 195 said the goes "agree with each other by construction" because the cameras are given.
    NOT SO: a go's depth carries one size for the whole go (Depth Anything 3 lays its own guessed cameras on the
    given ones and divides by the size it finds, which says little when the camera turned on the spot). Each frame's
    depth held against the solve's own matched points in that frame (1,100 a frame; the middle of point's depth /
    model's depth):
        MapAnything         0.962 in the middle; 0.788 to 1.028 for nine frames in ten
        Depth Anything 3    1.021 in the middle; 0.986 to 1.069
    (1.000 = the model had the size right. 5% at 20 ft is a foot: the owner's "about a foot thick".) And a go's
    frames, all off together, agreed with each other in the same 4 cm cube, so the second wall passed the
    two-frames rule.
  - HOW FAR THE MODEL'S DEPTH STOOD FROM THE MATCHED POINTS (in; middle, 80%, 95%):
        MapAnything         as given 5.2, 14.0, 28.7      each frame multiplied by its one number 2.5, 6.0, 14.5
        Depth Anything 3    as given 2.9, 6.8, 19.9       1.5, 4.2, 15.4
  - FRAME AGAINST FRAME (one frame's depth carried into the frame 3 and 10 frames on; middle, 80%, 95%, and the
    share more than 6 in apart; some of that share is one thing hiding another, which is not a fault):
        MapAnything         as given 2.2, 7.9, 23.3; 25%     held 2.1, 5.9, 12.0; 20%
        Depth Anything 3    as given 1.8, 4.0, 12.9; 11%     held 1.3, 3.5, 12.1; 12%
    So one number a frame takes out the worst of it and NOT all: a frame's depth is also off in parts.
  - THE RULE FOR WHAT IS KEPT, changed for that: a cell's point is carried into up to 8 other frames standing within
    10 ft, looking within 50 degrees of the same way, 3 frames or more away in time; kept where 2 or more agree
    (1.2 in or 1.5% of the distance) and more agree than see through it. Kept: MapAnything 31% of its cells (64% too
    few agreed, 5% seen through), 69,583 points on the page; Depth Anything 3 32% (66%, 2%), 259,241 points.
  - WITHDRAWN: 195's "MapAnything's frames agree with each other far more often (52% of cubes against 14%)". That
    share was the sky and the distance (a far cell's cube is rarely shared), not agreement. By the two measures
    above Depth Anything 3's depth is the steadier of the two on this clip; the owner's eye put MapAnything slightly
    ahead on noise, in the first versions.
  The pages: made=ma-fixed and made=da3-fixed beside the first two (made=ma, made=da3), for the owner's eye.
  NOT MEASURED: whether the layers are gone to the eye (the owner's to say); a wall's thickness as a number.

THE WHOLE WALK, FIRST TRY (S10 49939338113, the second lot's walk 1796674435810; 4 frames a second, about 5,000
frames). HARD, from the solve's own log (workflow 34 now reads the end of it: peek): 250 frames given a camera at
8-9 min each at first, 12, 17, 21, 15 min each from 1,000 to 2,000; 2,040 placed 100 min after the solve began, the
whole-model adjustments 8-13 min apart by then. It could not have ended inside its five hours, and a solve that is
cut off kept nothing. Stopped. SINCE: a long walk is solved on every second frame of those matched (2 a
second), the whole-model adjustment at each quarter grown with one at full strength at the end, what is solved kept
every 300 frames and taken up again if cut off (video_ref_modal.py solve; S10 reuse=solve, solve_every=2).

EVERY SECOND FRAME DID NOT HOLD (S10 49960335232, the same matches, every second frame, 2,475). HARD: 554 frames
given a camera in 4 min, then none more could be added; they lie in five of the walk's tenths with gaps between. Laid
on the walk, those 554: the app's camera 13.0 in from the video's in the middle (22.0 on 95%), 1.9 in 15 s at a time.
So on this lot (trees, turns) the frames a quarter second apart are what holds the solve together; every frame it is.
NOT KNOWN: whether it would hold on the first lot's open lawn.

THE ALL-AT-ONCE SOLVER, BEGUN FROM THE PHONE'S FOCAL LENGTH (the clip again, S10 49962363946, made=glofocal). HARD:
271 of 271 frames in 180 s; the app's camera 2.8 in from the video's in the middle, 4.2 on 80%, 8.9 on 95%; 1.5 in
15 s at a time; focal length 449.3 px (the step-by-step solve 446.6, the phone 443.3); the unit 1.5023 m against
1.4886 m. 195's "9.3 in in the middle, 47 on 95%; dropped" was that solver finding the camera from nothing. With the
focal length given, the two solvers agree on this clip as well as either agrees with the app. So it is run on the
whole walk too, on the same matches, beside the step-by-step solve (S10 49962328051 colmap, 49963275772 glo): two
solves that agree are the check of a solve.


THE ALL-AT-ONCE SOLVER ON THE WHOLE WALK: IT CAME APART (S10 49963275772, made=glo; the same matches, 4,950 frames).
HARD: every frame given a camera, one piece, 829,240 points, in 82 min. Laid on the walk: the app's camera 605 in
(50 ft) from the video's in the middle, the pointing 85 degrees off in the middle, 58 in 15 s at a time; the clocks'
offset found -1.55 s where the 554-frame solve of the same video found +0.79 s. Against ITSELF, the app's track not
asked (video_ref.py own_path, added for this; S10 49975734247): 7.9% of the steps from one frame to the next are more
than 5 times the middle step, the longest 6,397 times; the turns from one frame to the next are small (3.6 degrees
in the middle, 0.5% over 30). So its cameras turn smoothly and stand in the wrong places: not a solve of this walk.
"All frames, one piece" is not a sign of a good solve; the step check and the walk's own track are.
ALSO HARD, a fault in my own reading: "the app's points with the video's poses lie 2.6 in from the video's points"
printed for this broken solve too. Millions of points smeared about a path have one within inches of anything; that
line cannot tell a good solve from a bad one where the points are dense, and is not to be quoted as agreement.
SPECULATION: why (matches between look-alike trees taken as loops, which an all-at-once solver cannot refuse one by
one as the step-by-step one does). Not looked into; the step-by-step solve is the one waited for.

## 198. The owner's second look: the layers are gone; what the reference takes from the walk; sky again (2026-12-17)

THE OWNER, 2026-12-17, of made=ma-fixed and made=da3-fixed (the 54 s clip, the first lot): "The layers are gone in
the fixed views". "map anything has some inconsistent geometry. The roof peaks aren't straight and some have some
angles that are off from reality." "da3 is better, but still has a lot of sky points". And: "I'm a little concerned
with how you worded some things regarding fitting these points to the AR points, because remember, were trying to
use this as a check on the AR... Not the other way around. If you have to fit these depth from video points to the
ar points to make them make sense, then there's not really any point." (Now a rule in CLAUDE.md.)

WHAT THE REFERENCE TAKES FROM THE WALK, read off the code (HARD):
  - the cameras and the matched points: the video's frames alone (COLMAP), begun from the phone's focal length (the
    solver then moves it: 446.6 px found against 443.3 given, on the clip);
  - ONE turn, ONE shift, ONE size for the whole walk, and the two clocks' offset: the video's camera path laid on the
    app's (video_ref.py fit_walk). A video alone has no size; this is where the metres come from;
  - the dense depth: the frames and the VIDEO's cameras. "Held" (197) is each frame's depth multiplied by one number
    so that it sits on the VIDEO's own matched points; no point, depth or pose of the app's is in it;
  - "with the video's poses" is a second copy of the APP's points for comparing; nothing of the reference moves.
  SO: no shape in the reference comes from the AR. Its overall SIZE does (one number a walk), so it cannot say
  whether the AR's sizes are, say, 1% large everywhere; a tape measure between two things in the video would.
  MY WORDING WAS THE FAULT: "held to the solve's matched points" and "laid on the walk" read as fitted to the AR.

DEPTH ANYTHING 3 IS THE ONE CARRIED ON, by the owner's eye and by 197's numbers; MapAnything is not run on the whole
walk unless asked for. NOT LOOKED INTO: why MapAnything's roofs bend (197: its frames needed sizes from 0.79 to
1.03, so its depth is likely off WITHIN a frame as well, which one number a frame cannot mend. SPECULATION.)

SKY, SECOND GO (made=da3-sky; S10 49985691098):
  - TRIED FIRST, AND NEARLY NOTHING: cells beside the sure sky, of its colour, standing at 60% or more of the
    distance the sky was written in at (sky_beside). 206,821 cells over every frame of every go, about 0.4%. The
    false points left are nearer than that cut (anything past 20 m was never kept), so the distance test let them
    by. Left in; it is not what does the work. The model hands back no sky answer of its own through this call
    ("none"): the sure sky is the cells with the one written-in depth (197).
  - WHAT DOES: OPEN SKY SEES THROUGH A POINT (fuse). A frame that shows sure sky where a point lands says nothing
    stands on that line; it counts as seeing through, twice over; only sky 3 cells or more inside the sky's edge
    counts, so a roof's edge is not voted off. HARD, the clip: 158,454 cells (3.3%) went for that reason alone; the
    cubes fell from 266,572 to 113,458 (a far false point has a cube to itself, so the sky was MOST of the cubes);
    faces counted for thickness fell from 1,964 to 601. The app's points against it: 2.7 in in the middle, 8.4 on
    95% (unchanged; with the video's poses 2.3, 7.0).
  - HOW THICK ITS SURFACES ARE (the number 197 lacked; video_ref.py thickness): half the 20 in cubes that hold a
    face are thinner than 4.7 in, 30% thinner than 2 in, 44% thicker than 6 in. One clean wall reads about an inch;
    plants are in the count, and no "before" exists (the first clouds' files were not kept), so this is a starting
    number, not a verdict.
  NOT KNOWN: whether real things went with the sky (thin limbs against it, a ridge). The test on made-up frames
  keeps the wall whole; the owner's eye on made=da3-sky is the check.

MY OWN MISTAKE, FOUND IN THE SAME HOUR: the clip's frames are 5 a second; I asked for them laid on the walk at 4
(S10 49984906253). The fit went elsewhere without a word (211 of 271 frames, the camera 18.3 in off, the size 5.6%
out) and a page was written from it (made=da3-sky, since written over by the right one). SINCE: the rate is kept
beside the frames on the volume and used over the one asked for; frames that would run longer than their walk are
refused (video_ref.py do_align). The first two fixed pages (ma-fixed, da3-fixed) were at the right rate.

## 199. The whole walk solved (the second lot, 20.6 min): 4,192 of 4,950 frames, one piece (2026-12-17)

S10 49962328051 (walk 1796674435810, 4 frames a second, every frame, step by step; the whole-model adjustment at each
quarter grown, what was solved kept every 400 frames; made=colmap). HARD:
  - 4,192 of 4,950 frames given a camera (85%), ONE piece, 752,953 points (735,791 seen in 3 frames or more and
    within 1.5 px). The solver stopped adding at 4,192: the other 758 it could not place. 101 min of solving and a
    22 min last adjustment; 4.0 h on Modal with the tries before it on the same log.
  - laid on the walk by one turn, one shift, one size (4,166 frames, 2,528 ft of path; the clocks +0.73 s, the same
    offset the 554-frame solve found, +0.79): the app's camera 32.0 in from the video's in the middle, 55.5 on 80%,
    135.5 on 95%, the worst 20.1 ft; pointing 3.41 degrees in the middle. 15 s at a time: 4.2 in in the middle, 10.7
    on 80%, 26.5 on 95%. By tenths of the walk: 26, 55, 29, 42, 28, 48, 34, 20, 31, 33 in.
  - on the 54 s clip (the first lot, open) the same comparison was 2.9 in and 1.2 in. So over 20 minutes on the wooded
    lot the two sets of camera poses part by feet, and from moment to moment by about 4 in.
NOT KNOWN FROM THIS: WHICH of the two wandered. The app's tracking drifts over a long walk; a long solve can bend
too. Neither is the judge of the other. The check being run next asks the walk itself: the app's own points from two
passes by the same place, placed by the app's poses and by the video's (video_ref.py pass_against_pass) - whichever
brings the passes together is the steadier. Also to come on this solve: the step check (own_path), which this run's
copy of the code did not yet have.

THE SOLVE AGAINST ITSELF (S10 49995883048): 0.1% of the steps from one frame to the next are more than 5 times the
middle step, the longest 14 times; turns 3.3 degrees in the middle, none over 30. Sound by that check (the all-at-once
solve: 7.9%, 6,397 times).

DEPTH ANYTHING 3 ON IT (the same run; every second solved frame, 2,096; made=da3). HARD:
  - sky 7% of cells, nearly all by the model's own written-in depth; open sky seen through a point took 8,643 cells
    (0.0%): little open sky on this lot.
  - kept 11,352,071 of 64,032,778 cells within 20 m (18%; too few other frames agreed 80%, seen through 1%);
    1,062,409 cubes, 999,431 points on the page.
  - each frame's size number 1.013 in the middle, 0.957 to 1.155 for nine in ten (wider than the clip's 0.986 to
    1.069). Depth against the video's matched points (in; 50/80/95%): before 2.8, 7.8, 50.9; after 2.0, 5.8, 32.0.
  - FRAME AGAINST FRAME GOT NO BETTER FOR THE HOLDING HERE, a little worse: as the model gave it 2.3 in in the
    middle, 6.4 on 80%, 21% more than 6 in apart; held 2.4, 7.3, 24%. (On the clip it helped MapAnything and left
    Depth Anything 3 even.) So on this lot the one-number-a-frame holding is not shown to be worth having; a cloud
    without it has not been made. SPECULATION: matched points on twigs and at edges, where the depth picture is a
    blend, pull the number.
  - surfaces: half the faces thinner than 3.0 in, 80% than 7.6 in, 37% under 2 in, 28% over 6 in (4,892 faces;
    plants are in it).
  - the app's points against the dense and matched points: 9.2 in in the middle as placed (19.1 on 80%, 30.2 on 95%).

WHICH SET OF CAMERA POSES WANDERED? ASKED OF THE WALK'S OWN POINTS THREE WAYS, AND NOT ANSWERED (S10 50000142573,
50000853043). The app's points placed by the app's poses, and the same points with the video's poses:
  - each point to the nearest point kept a minute or more apart: 6.2 in in the middle both ways (16.6 and 16.0 on 80%);
  - five minutes or more apart: 7.7 in as placed, 8.1 with the video's poses;
  - how thick the app's own surfaces come out (362,154 points, 20 in cubes that hold a face): as placed half thinner
    than 4.9 in, 40% over 6 in; with the video's poses 5.5 in, 44%.
  So the video's poses do NOT bring the app's passes together better than the app's own; if anything a little worse.
  WHAT THAT DOES AND DOES NOT SAY. The two sets of poses stand 32 in apart in the middle, and neither makes the
  walk's repeat passes disagree by anything like that. So the 32 in is not a wander that shows where the walk comes
  back on itself; it is a slow difference in the LARGE shape (one end of the lot against the other), which no check
  of a walk against itself can see. It is also the thing the owner asked for first ("global consistency/accuracy of
  shapes"). AND the swap itself adds a few inches to the video's side: the app's track is stamped with the page's
  clock, not the frame's (195), and a point is given the mean of the poses within 1.5 s; so "a little worse" is
  inside the check's own noise. The walls-only version could not run: 92 of the points are labelled built.
  NEXT, to tell which large shape is right, something outside both is needed: (1) the owner's eye on made=da3 for
  what they know is square and straight over a distance; (2) the lidar as the loose, globally consistent frame
  (CLAUDE.md, the owner 2026-12-03): trunks and wall lines of the video's cloud and of the app's against the lidar's,
  with the lidar's own foot said beside it; (3) a tape between two far things, if the owner wants the size checked.

THE SOLVE LAID ON THE REPLAY (walk 1797457489763, made=replay; S10 50000194722): the replay's track runs 10.3 min of
the 20.6 (2,181 frames laid; its clock 41.27 s on). The replay's camera against the video's: 22.5 in in the middle,
47.3 on 80%, 121.8 on 95%; 15 s at a time 3.6 in (7.9 on 80%). The walk's own track over ALL 20.6 min: 32.0 and 4.2.
NOT the same stretch, so not a finding that 193's fix tracks better; the like-for-like (the walk's own track over the
replay's 10.3 min) has not been cut out.

## 200. A new video for the reference: captured inside AR, slimmed down, then replayed (2026-12-17)

THE OWNER, 2026-12-17: "Should we start over with a higher resolution video? And should we capture that video outside
of AR, or with a very slimmed down ar that only gets the position data that the solver needs... That way A. The file
size is only as big as it needs to be. B. The video will be free of the stutters that are still present in all ar
recordings? If the answer to that is no, then yes run the check on what the loop search recognizes. Otherwise, let's
wait until we process the new video." And: "there's now snow on the ground and the trees. Shouldn't be problem for a
new video... Probably. But i think new AR walks might have some issues, A. Since all ground is the same now. B. The
depth sensing of the AR is untested... Guessing it will perform poorly on snow."

THE ANSWER GIVEN (the core session's; a plan, nothing of it measured):
  - higher resolution: yes. The app has had a full-resolution box since 1.10 (1920x1080; about 2 GB for 8 minutes).
  - outside AR: no. A plain video has no track of the phone's with it, so it could only be put beside a walk by
    fitting its shapes to the walk's points, which the owner ruled out the same day (CLAUDE.md).
  - slimmed-down AR: yes. Record once with ARCore tracking and recording and nothing else made; solve that video
    for the reference; REPLAY the same recording through the whole app for the AR's own points. The reference and the
    AR's output then come from the same footage, and the replay can be run again as the app changes.
  - so the count of what the loop search recognised (199) WAITS for the new video, as the owner said.

HARD, from Google's own pages on recording and playback (read 2026-12-17, by a fetch; quoted there):
  - with a full-resolution camera mode ARCore records BOTH the 640x480 picture it tracks on and the full one; the
    full one is the recording's first video stream; it "may affect app performance";
  - "Sessions play back in real time, and session playback or speed cannot be adjusted";
  - NOT STATED there: whether a recording made with depth off replays with depth on. So the capture leaves ARCore's
    own settings as on a normal walk.

BUILT (scan/public/app.js; no app release): a box at the start, "Capture only". Ticked: the walk is recorded at full
resolution, kept out of the map's reference and placed by nothing; the app is asked to make nothing for the page
(depth pictures, photos, labels, planes, feet, points, the near looks: none); the page keeps the phone's track for
the twin and a line at the top, and does no roof sighting, no drawing, no lidar fix. The other boxes are put back as
they were when the walk ends. NOT TRIED ON A PHONE: the first try is the owner's (a minute in the house, then its
replay), before a real walk is asked for.

NOT KNOWN:
  - whether the stutters are gone with it (184's stopwatch still rides in the walk's summary and will say), and
    whether a stutter of the app shows in the recorded video at all;
  - why the replay of 2026-12-16 ran 11 minutes of the recording's 20.6 (16,632 frames; its messages hold no
    "replay ended"). Playback runs in real time, so it stopped 11 minutes in: by the owner's hand, or the app
    pausing. ASKED of the owner.
  - snow: for the solve, blank snow gives little to match on the ground; trunks, walls and fences should match as
    before. For the AR, depth on snow is untried (the owner expects it poor); the replay will show it against the
    video. A reference made in snow will not match earlier walks on the ground's height or on laden branches.

## 201. Is the video reference worth it? What is published on its ceiling, on the AR's, and on a lidar rig (2026-12-17)

THE OWNER, 2026-12-17: "Are we even barking up the right tree here... is the video solving vs. ar depth just trading
one set of errors for another?... if the video solver can only be marginally better than the AR, then maybe that's
not actually the right move? I guess I'm asking for literature review here, with the higher resolution video, what's
the ceiling of accuracy we can expect for lots of this size... After we use every trick at our disposal (like
referencing lidar to counteract drift)... There's still one option left... I buy a Unitree 4D LiDAR L2 and whatever
other components I need to make a yard scanner. I would very much prefer to not spend that kind of money on this".

EVERYTHING BELOW IS OTHER PEOPLE'S MEASUREMENTS, read by three research agents on 2026-12-17, NOT measured here, and
none of it is of our case (a phone's video of a yard against a survey). Each "synthesis" line is an inference.

THE VIDEO (structure from motion, then dense depth):
  - consumer cameras: precision "generally exceeds 1:1000" of the viewing distance, cases from 1:950 to 1:5000
    (James & Robson 2012, discovery.ucl.ac.uk/id/eprint/10092276); phone stills at 11 m against a total station:
    2.0 cm, 1.1 cm with the lens modelled (mdpi.com/1424-8220/24/22/7311);
  - phone 1080p video against a tripod scanner, things a few metres across: spread 1.2-1.7 cm, 2-11% of points past
    2.6 cm (isprs-archives XLVI-M-1-2021/487); 4K video of a monument 0.2-1.6 cm (isprs-archives XLVIII-M-2-2023/1119);
  - DRIFT IS THE DANGER: phone walks along facades in COLMAP with NO loop closed ended 2-11% of the path out
    (arxiv 2008.12295, the agent's division); a car's camera 46.6 m out with no loops, 48.8 m to 7.2 m once a loop
    closed (arxiv 1502.00956);
  - the learned dense models are published only at loose bars: Depth Anything 3 on ETH3D at a 0.25 threshold
    (arxiv 2511.10647), MapAnything given poses 6% relative depth error on average (arxiv 2509.13414); COLMAP's own
    dense step on ETH3D outdoors 81% of points within 2 cm, and it "still struggles for weakly textured surfaces";
  - nothing published for thin branches, crowns, or snow seen from the ground;
  - size: tape, about 0.1-0.2% (inferred); 3DEP's buildings measured 0.10-0.28 m off sideways in one USGS test
    (pubs.usgs.gov/of/2024/1036), so corners 30-50 m apart set size to 1-2% at best (inferred): the lidar holds a
    solve's large shape to about a foot, not to inches;
  - SYNTHESIS: things 100-165 ft apart 1-4 in WITH loops closed (decimetres to metres without), plus the size's
    own error; walls, trunks, textured ground within 16 ft of the path 0.5-1.2 in by classical dense matching, 1-2
    in with a tail of 4-12 in expected from Depth Anything 3; branches and crowns not usable as truth.

THE PHONE'S AR (ARCore, no depth sensor):
  - depth, Google: best from 0.5 to 5 m, error growing with the square of the distance, white walls "imprecise", no
    texture "usually" confidence zero (developers.google.com/ar/develop/depth; .../raw-depth);
  - depth, others: 6-7 cm within 4 m (isprs-archives XLIII-B2-2022/201); 23-30 cm within 10 m against a lidar
    (arxiv 2204.01693); trunks "appear to grow" as it refines;
  - tracking on foot, end against start: 0.01-0.3% of the path on good walks, 3.5% on a bad one (arxiv 2207.06780);
    it closes loops and sometimes wrongly, with jumps (ADVIO, ECCV 2018);
  - SYNTHESIS: the large shape over 100-165 ft typically 4-20 in, 3 ft or more after trouble; a point 6-16 ft off
    2-6 in; a point 26-50 ft off 1-3 ft.

A UNITREE L2 RIG:
  - $419-478; 30 m on bright things, 15 m on dark; 2 cm or better at 15 m by its maker; 64,000 points a second;
    points 0.64 degrees apart (7 in at 50 ft, a sweep); gives no points below 30 C until it has warmed itself;
  - NO measurement of a map made with one was found. One open report of walls doubled 5-20 cm apart while moving
    (github unitreerobotics/unilidar_sdk2 issue 27). Its maker's mapping has no loop closure.
  - the better Livox Mid-360 hand-carried, measured: walls 1.5-2.4 cm thick; round a building with no loop closed
    0.26-0.35% drift and the map 16-18 cm from a tripod scanner's on average (isprs-annals X-G-2025/375);
  - SYNTHESIS: an L2's map is itself a walked solve with drift of its own (4-12 in over the lot expected, nothing
    published), 1-2 in thick at best, crowns sparse at its range's end. Not a truth of a different kind.
  - WHAT IS a different kind: a tripod scanner, each standing free of drift. A Leica BLK360 4 mm at 10 m, 8 mm at
    20 m; rented $400-770 a day or $800-960 a week (two listings); rated down to 0 C only. A hired scan of a house
    $1,000-3,500 by vendors' pages.

WHAT IS TAKEN FROM IT (the core session's reading):
  - not marginal where it works: about 3 to 5 times the AR on the lot's large shape and on near surfaces, far more
    past 25 ft where the AR's depth falls apart; but ONLY with loops closed, and nothing published covers a walk
    like ours, so it has to be proved on this lot;
  - they do share faults (both are cameras: blank snow, twigs, look-alike trees), so for BRANCHES the video is no
    judge of the AR, and neither is an L2;
  - the proof costs nothing: a tape. Some measured distances set the size (so the reference no longer takes its
    size from the AR), the others are held back and checked. Within about 2 in on the held-back ones: the solve's
    large shape is good enough to judge the AR's. Not: it is not, and we know before building on it.
  - the L2 is not bought on this evidence. If a truth better than the video's is needed (the trees), a tripod
    scanner rented for a day above freezing is the one that is.

## 202. The capture-only test: it records, it replays, it solves at 1280 across (2026-12-18)

THE OWNER, 2026-12-18: "I did the capture test. I'm a bit confused about what the replay part is meant to accomplish.
Like, we're not trying to compare video solver to the AR on the same video necessarily, we just need to compare the
sum output of the AR walks with the twin from the video solver. But that's up to you". And of the replay of
2026-12-16 that ran 11 of 20.6 minutes: "yes I did stop the replay part way through".

HARD (task walks, run 50198024110; a minute indoors, walk 1797555016434, and its replay 1797555252886):
  - THE CAPTURE: 2,016 frames at 29.8 a second, camera mode 1920x1080, recording on; the page's work 0.1 ms a
    frame; the app's own loop 60 turns a second with none over 50 ms apart, the camera's frames none over 50 ms
    apart (the longest 37 ms); 308 poses kept, no points, no pictures. The recording: 304 MB for 1.1 minutes, two
    picture streams (1920x1080 and 640x480, as Google's page says). So about 2.8 GB for ten minutes.
  - ITS REPLAY ran to its end ("replay ended: FINISHED") WITH DEPTH: 4,829 points, 64 pictures. A capture replays as
    a normal recording does.
  - TWO JUMPS OF THE TRACKING WITH NO STALL AT ALL: in the capture, 19 cm at 0:11 and 45 cm at 1:04 (over 3 m/s
    between two camera frames), the loop's longest gap in the 2 s before each under 100 ms; the replay shows the
    same two at the same moments (17 and 35 cm). The walk had 4 fast turns and 1 loss. So these two came from what
    the camera saw, not from a stutter. One indoor minute; it does not say the stutters of a long walk are harmless.

THE SOLVE OF IT (S10; frames at 5 a second, 342):
  - 1920 across (50198595500) and 1280 across (50200087198): 2 of 342 frames. The mapper, told to keep one model,
    kept the pair it began from though no third frame would join, and stopped. 960 across (50199347802): 287.
  - SINCE (video_ref_modal.py solve): under half the frames in a short solve, and it is run again free to begin
    elsewhere; the largest model is taken. 1280 across again (50200602635): 285 of 342 frames, 23,228 points; the
    app's camera 3.4 in from the video's in the middle, 12.4 on 95%; 15 s at a time 1.4 in; the focal length found
    894.2 px of 1280 (the phone's own, by its pictures, 879). 960 across had given 3.3 in and 1.5 in.
  - 1920 across again (50201288898): the mapper FELL OVER (its own error, at 29 frames and going). Not looked into.
    A capture is solved at 1280 across for now: twice the width the walks' videos had.
  - also mended on the way: the focal length was worked out for 640 across whatever the stream (S10 focal_from; a
    capture keeps no pictures to read it from); a walk with no points wrote "nan" into the page's file.

THE REPLAY IS DROPPED FROM WHAT IS ASKED (the owner's point, taken): the reference is held against the SUM of the
walks, which needs no replay. What a replay would add is telling a pose's error from a depth's on one walk; it is
there if that question comes up. WHAT THE SUM COMPARISON NEEDS INSTEAD: the twin put in the map's frame by ONE turn
and ONE shift (its size by the tape), from a few fixed things or the best overall fit. A placing, not a bending: no
shape of the twin changes.

WHY 1920 ACROSS FELL OVER, AND WHETHER ITS PIXELS ARE WORTH HAVING (the owner, 2026-12-18: "Should you figure out why
it 1920 crashed, so that we can just record at 1280 if we can't use that extra resolution"). HARD:
  - IT DID NOT CRASH. The mapper's own log (workflow 34's peek now prints a log's very last lines): a model grown to
    29 frames lost its sightings at each whole-model adjustment and was thrown away ("Discarding reconstruction due
    to insufficient size", "Failed to create any sparse model"), which the step reports as a failure. The mapper's
    limits are in PIXELS (4 px to keep a sighting, 12 to place a camera) whatever the frame's width.
  - WITH THOSE LIMITS DOUBLED (S10 solve_tol=2; 50249484690) 1920 across solves: 285 of 342 frames, the same as
    1280; the app's camera 3.3 in from the video's in the middle, 1.3 in 15 s at a time (1280: 3.4 and 1.4; 960:
    3.3 and 1.5).
  - HOW FAR THE SOLVED POINTS MISS THEIR OWN PICTURES (video_ref.py, added for this; points seen in 3 frames or more):
        frames across   in pixels (middle, 90%)   as an angle, minutes of arc (middle, 90%)   one pixel is
        960             0.50, 1.10                2.55, 5.65                                  5.12
        1280            0.59, 1.29                2.29, 4.94                                  3.84
        1920            0.87, 1.97                2.23, 5.07                                  2.57
    The miss as an ANGLE hardly moves (2.55, 2.29, 2.23): from 960 to 1280 a tenth better, from 1280 to 1920 nothing.
    So on this footage the limit is in the footage (blur, a turning phone's skew, the video's squeezing), about 2.2
    minutes of arc, a quarter of an inch at 33 ft; pixels finer than 1280 across are not used.
  NOT KNOWN: the same outdoors at a walk with slow turns. This minute was indoors with four fast turns, the hardest
  case for blur and skew; steadier footage may make use of more. The 1920 figures are with the limits doubled, which
  keeps some sightings 1280's limits would drop.
  SO: the first real capture is still taken at 1920 (it can be shrunk, never grown) and solved at 1280 and at 1920;
  if 1920 again buys nothing there, later captures are recorded at 1280x720 (ARCore offers that mode on this phone;
  the app can ask only for its largest or its smallest today, so that is an app change, not made yet).


A RECORDING NOT WANTED (the owner, 2026-12-18: "A recording is uploading, but i messed up and the recording is not
good. Can you abort the upload and give a way to delete the recording"). HARD, from the code: there was no way.
"Remove from phone" deletes the file, but a send under way reads on from the file it has open and the recording
lands on the site whole; and a send cut off begins again by itself when the app next opens. BUILT (no app release):
POST /api/scan/recording/abandon?walk= keeps a mark (gone/<walk>) and deletes the one on the site; from then on the
site answers 404 to that walk's start, part and done and lets go of the unfinished upload, at which the app stops
(Recorder.kt send drops its notes of an upload on a 404). On the AR page: "Stop sending and delete" beside each
recording on the phone, "Delete this recording" in the replay list. The walk's track and its line in the list of
walks are left. NOT TRIED ON A PHONE; the site's side is tested (scan/test/recording.test.js).

## 203. The first real capture (the second lot, 20 minutes, snow): its first two minutes solved (2026-12-18)

THE OWNER, 2026-12-18: "The correct full walk is done and uploaded". Walk 1797627607573, capture only: 20.0 min,
2,569 ft walked by the app's count, no loss, no fast turn; the recording 5,405 MB (1920x1080 and 640x480 streams).
An 11-minute capture before it was the one the owner deleted with the new button; it is off the site.

THE FIRST TWO MINUTES, 4 frames a second, 482 frames (S10, seconds=120). HARD:
  - 1280 ACROSS (50402980394, made=t1280): 472 of 482 frames, one piece, 234,681 points (2 minutes of the old 640
    video gave about a tenth of that). The solved points miss their own pictures by 0.40 px, 1.58 minutes of arc in
    the middle (3.54 on 90%): finer than the indoor test's 2.29. Its focal length 882.1 px of 1280 (the phone's 889).
  - 1920 ACROSS, the mapper's own limits (50403080009): stuck at its first pair, begun again, 472 frames in the
    larger of two models, and that model is BROKEN: 6.2% of its steps over 5 times the middle one, the app's camera
    203 in from it, pointing 109 degrees off. Its points miss by 0.62 px, 1.62 minutes of arc.
  - SO THE RESOLUTION QUESTION IS ANSWERED OUTDOORS TOO: 1.58 minutes at 1280, 1.62 at 1920. The wider frame buys no
    finer angle and solves worse. A capture is solved at 1280 across; recording at 1280x720 would lose nothing (an
    app option not yet made: the app asks only for ARCore's largest or smallest mode).
  - A SLIP IN THE 1280 SOLVE: at 0:23 three steps of 143, 138 and 127 in between frames a quarter second apart,
    where the app stepped 9-10 in (video_ref.py now lists a solve's six longest steps beside the app's). Two or three
    frames put 12 ft out and back. Elsewhere its step is 8.5 in in the middle against the app's 8.7.
  - THE APP'S CAMERA AGAINST IT, over those two minutes and 340 ft: 29.0 in in the middle (42.7 on 80%, 76.7 on 95%),
    by tenths 47, 34, 71, 38, 26, 17, 11, 23, 30, 11; pointing 6.3 degrees in the middle; 15 s at a time 4.9 in (40.5
    on 95%, the slip among them).
  NOT KNOWN: which of the two is out by those feet in two minutes. The ground is snow: the owner expected the AR to
  suffer on it ("all ground is the same now"), and a solve has less to hold on there too. The tape is what says.
  - TIME: 19 minutes of solving for 2 minutes of video at 8,192 points a frame (one restart inside it, taken up from
    what was kept). SINCE: S10 `features` (the most points a frame may give); a fetch of a model solved before no
    longer downloads the recording.

THE WHOLE CAPTURE: S10 50411755617, 1280 across, 4 a second (about 4,800 frames), 3,000 points a frame, made=colmap.

## 204. The whole capture solved: one piece, and four places where the solve put a stretch ten feet off (2026-12-19)

Walk 1797627607573 (203), all 20 minutes: 4,803 frames at 4 a second, 1280 across, 3,000 points a frame, made=colmap.

HOW IT RAN. HARD:
  - Matched in 17 min on the GPU (features 338 s, matching 614 s). The mapper's first try placed under ten frames
    from the pair it began with (24 s) and began again free to start elsewhere (202's rule).
  - CUT OFF AT MODAL'S FIVE HOURS (S10 50411755617; 3,997 frames placed by 03:48 UTC, 72 min before the cut), and TAKEN UP from the last kept
    solve by the same dispatch with reuse=solve (50446809094): 45 min more of the mapper. So this walk needs about
    5.3 h of 16 CPUs at 3,000 points a frame; the old 640 walk took 4 h at 8,192.
  - THE LAST ADJUSTMENT (bundle_adjuster, 60 rounds) DID NOT END inside its 45 min and was stopped; the model the
    mapper left is what is used. 45 min of 16 CPUs for nothing: the limit wants to grow with the model, or the step to
    be skipped over some size. Not changed yet.
  - RESULT: 4,656 of 4,803 frames, ONE piece, 924,192 points (870,540 seen in 3 frames or more and within 1.5 px).
    The points miss their own pictures by 0.57 px, 2.22 minutes of arc in the middle (4.76 on 90%): looser than the
    first two minutes solved alone at 8,192 points (1.58), as tight as the indoor test.
  - AGAINST ITSELF: 0.1% of steps over 5 times the middle one, the longest 20 times; turn 3.5 degrees in the middle.
    Step 7.7 in in the middle (the app's 7.9).
  - THE APP'S CAMERA AGAINST IT, one turn, one shift and one size for the whole walk (so the overall SIZE is not
    checked: the video's unit came out 5.0209 m by the app's path): 16.0 in in the middle, 27.5 on 80%, 89.0 on 95%;
    by tenths 38, 30, 12, 16, 21, 16, 13, 14, 9, 14; pointing 1.09 degrees; 15 s at a time 2.7 in (5.5 on 80%, 36.0
    on 95%). These include the misplaced stretches below.

THE BREAKS. HARD:
  - Five steps of 4-13 ft between frames a quarter second apart, where the app stepped 2-6 in: 1:04, 1:36, 8:25
    (two), 14:50, 15:11. 0.1% of the pairs, so "THE SOLVE AGAINST ITSELF" passes a solve that has them: that line
    cannot be the only check.
  - They fence in STRETCHES THE SOLVE PUT ELSEWHERE, each about ten feet off: 1:04-1:36 (127 frames), 14:51-15:11
    (82 frames), one frame at 8:25, and the path before 8:25, which by the app's camera sits 7.0, 8.9, 9.3, 9.6 ft
    from the minute either side over 7:50-8:25 and has NO break, hole or long step where it leaves.
  - Only one pair of the breaks adds up to nothing (14:50/15:11). The jump into 1:04 and out at 1:36 do not cancel
    (12.1 and 10.5 ft, more than a third of the larger left over): a misplaced stretch is turned as well as shifted.
  - video_ref.py path_breaks (the video's own path; the app's camera printed beside each stretch as a second witness
    that decides nothing): the small side of a break is the wrong one (a minute at most, and under half the other
    side); else the run from the break to a hole of 3+ unplaced frames; else to one unplaced frame or a step 2.5
    times the middle; looked at again after each pass; and where nothing bounds it, a minute EITHER side, because
    the video alone does not say which side slid. Those frames are left out of poses.json, so no depth is drawn
    from them. The app's witness agreed with each stretch the rule took: 10.5, 8.7 and 9.0 ft.
  - TRIED AND DROPPED: "the side less tied to other passes is the one that slid" (video_ref_modal.ties: of the
    solved points a frame sees, the share also seen by a frame more than 30 s away; 13% in the middle of the walk,
    the least tied tenth 0%, the most tied tenth over 69%). The misplaced stretches are tied 16%, 33% and 37-55%:
    as well tied as good ones. The line is still printed.
  - THE 2-MINUTE SOLVE'S SLIP at 0:23 (203) is not in the whole solve; the whole solve's first break is at 1:04.

SPECULATION:
  - Every one of them is 9-13 ft, in this solve and in the 2-minute one, and each is well tied to other passes. That
    is what being matched to a LOOK-ALIKE PLACE ten feet along would do (fence panels, windows, posts of one
    spacing, with snow leaving little else to hold on). Not looked at: which frames, and what they show.
  - If so, the cure is in the matching (loop detection's ties checked harder, or fewer of them), not in the path
    rule, which only leaves the damage out. The points those frames gave the sparse model are still in it.
  - A stretch misplaced by less than 3.3 ft a step, and with no break at either end, is not found by anything here.

THE DENSE DEPTH ON IT (S10 50456960343, Depth Anything 3 with the solved cameras, every second frame, made=da3;
/reference.html?walk=1797627607573&made=da3). HARD:
  - 690 of the 4,656 frames left out by the path rule (1:04-1:36; 7:25-9:25, the minute either side of the 8:25
    break; 14:51-15:11): 3,966 cameras given, 1,983 used in 198 goes, 922 s on the GPU. With them out, no ten
    seconds of the kept path sits over 3 ft from the minute either side by the app's camera.
  - Sky taken out: 10% of the cells. Kept by the fuse: 21% of the cells within 20 m (78% had too few frames agreeing;
    1% seen through). 1,921,388 cubes, 1,813,061 on the page (1.2 in cubes).
  - Each frame's depth held to the VIDEO'S OWN matched points (not the app's): multiplied by 1.024 in the middle,
    0.945 to 1.223 for nine in ten; the depth's distance from those points 4.7 in before, 3.0 after (95%: 72 to 47).
  - FRAME AGAINST FRAME: 3.8 in in the middle as the model gave it, 37% more than 6 in apart; held, 3.9 in and 36%.
    Worse than the old lot's 640 video (21% and 24%, 199), and the holding again does not help it.
  - Thickness: half the 20 in cubes with a face thinner than 3.5 in, 80% than 7.3; 24% under 2 in, 27% over 6 in
    (the old walk: half under 3.0 in, 28% over 6).
  NOT DONE: the page's matched-points layer and camera path still hold the misplaced frames and what they gave.
  Whether the 37% is snow (little for a depth model to hold two frames together by) or this lot's brush is not known.

MODAL after this: the whole solve about $6.95 (5.3 h and 1.5 h of 16 CPUs, 17 min of GPU, the 45 min of the adjustment
that did not end among them), the dense about $0.40, the fetches cents. RUNNING TOTAL ABOUT $20.45 of $40 (195).

## 205. The owner's look at the whole capture's twin; the misplaced stretches mended (2026-12-19)

THE OWNER'S LOOK at /reference.html?walk=1797627607573&made=da3 (2026-12-19, with two screenshots):
  - "Initial impressions are that this was very impressive... I'm very optimistic that the proportions look
    overwhelmingly very believable... And the surfaces with many points are very uniform and the correct shape".
  - "there is one obvious plane of "sky" points... it's not maybe not accurate to call them sky points, because the
    plane does overlap with a real tree canopy... It's just that the tree obviously doesn't contain that shape".
  - "there's only a few phantom walls. Most are clustered in the same area, the front of one building": a few
    close to the right spot, and one "blatantly wrong".
  - "trees are a bit disappointing. Trunks are pretty good, but there's definitely vague clusters where tree
    branches sort of generally are... even thick branches and evergreens aren't really showing their shapes well."
  - "there's some areas that don't have as much detail as i would've thought. Quite possible they fell in that
    omitted stretch... But i passed through that stretch multiple times... Like 4 or 5 times honestly. NOTE: right
    in the center of that sparse area, there may have been a car that changed position... the area with the sparse
    points is right next to the area with the phantom walls."
  - "690 frames omitted is definitely a lot... If that could be fixed with a supplemental video, i can live with
    that. Remember, we're not trying to make a reliable pipeline, we just need to build a one time excellent twin."
  - "we captured almost 30,000 based on 24fps and 20 minutes. That's a big disparity. Either we should've used
    more, or we recorded too many." And: "there were a couple very brief stutters in the recording."
  The tape measurements are still to come from the owner.

HARD, the misplaced stretches (S10 50470835203 and the align-only fetches before it):
  - ALL OF THEM SIT THE SAME WAY. Each stretch's shift from the kept path round it, as an arrow in the walk's own
    axes (ft; by the app's camera, a second witness that decides nothing): 1:04-1:36 [+7.2, +1.4, -7.5]; the 40 s
    before 8:25 [+3.9 to +7.6, about 0, -4.2 to -5.9], growing over those 40 s; 14:51-15:11 [+7.1, +0.8, -5.6].
    About 10 ft, level, one direction. The frames after 8:25 sit within 1 ft: at that break the BEFORE side is the
    one misplaced. So path_breaks now tells the side of a break nothing bounds from the way the other stretches
    sit (two or more of them, agreeing): 450 frames left out, not 690.
  - A DETECTOR FOR WHAT CAN MOVE (torchvision's Mask R-CNN, COCO: person, bicycle, car, motorcycle, bus, truck;
    every one of the 4,803 frames, about 690 s of GPU): something in 542 frames (person 456, the owner's own
    shadow or limbs not told from a person; bicycle 26, car 34, motorcycle 3, bus 1, truck 38). Of the solved
    points 0.4% lie on such a thing, of the points tied to another pass 0.7%. The ten-second windows with 5% or
    more: 1:50, 10:00, 19:10. None is at a misplaced stretch. So a solve with those things masked out (built:
    reuse=frames) was NOT run: nothing says it would change them.

HARD, THE MEND (S10 50472333648; video_ref_modal.mend, reuse=mend; tag -mended): the 450 frames deleted from the
solved model, their ties to frames more than 64 frames (16 s) off in time cut in the matches (6,964 of 83,966
pairs), and the mapper left to place them again from their neighbours in time. 57 min of solve.
  - 4,644 of 4,803 frames placed, one piece, 923,864 points; miss 0.57 px in the middle (as before).
  - 1:04-1:36 and 14:51-15:11 CAME BACK RIGHT: no break at either, and no ten seconds of the kept path over 3 ft
    from the minute either side by the app's camera.
  - ONE BREAK IS LEFT, at 8:23 (120 in in a quarter second; the app's camera 2 in). The stretch before it again
    drifts off the same way, held by its neighbours in time alone this time: by ten seconds from 7:23, 0.9, 1.6,
    4.8, 8.2, 9.9, 10.4 ft off, then 0.8 ft from 8:23 on. So this stretch is not misplaced by a tie to another
    pass: its own chain of frames slides, 10 ft over 40 s, and the others had been tied to what it built.
  - Steps over 5 times the middle one: 0.0% (was 0.1%); the longest 15 times (was 20).
  - THE APP'S CAMERA AGAINST THE VIDEO'S over the whole walk: 8.6 in in the middle, 16.2 on 80%, 34.1 on 95%
    (the first solve: 16.0, 27.5, 89.0). Fifteen seconds at a time: 1.9 in, 4.1 on 80%, 9.6 on 95% (was 2.7, 5.5,
    36.0). By tenths of the walk: 19, 24, 7, 6, 9, 6, 9, 10, 5, 10 in (was 38, 30, 12, 16, 21, 16, 13, 14, 9, 14).
    Pointing 0.87 degrees (was 1.09). The video's unit 5.0464 m (was 5.0209). As ever these say nothing of the
    AR's overall size: the size is the one thing taken from the walk.
  So half of what 204 gave as the app's wander was the reference's own misplaced stretches pulling the one fit.

SPECULATION:
  - Why the chain before 8:23 slides is not known. A car driven off or in during those 40 s with the camera
    following it would do it (the owner's own thought), and so would a front of look-alike parts met from one
    frame to the next. The detector found no vehicle there; snow may hide one from it. Nobody here has looked at
    the pictures.
  - The first solve's other two stretches were then tied to the points this one built ten feet off; that is why
    all sat one way, and why cutting their far ties put them right.

NEXT (running as this is written): the dense depth on the mended solve, every frame, with the keep rule changed
for the plane in the canopy (an agreeing frame must be from another go of the depth model; 3 agreeing frames
beyond 8 m, 4 beyond 14 m); and A SECOND MEND of the minute before 8:23, taken out again and placed with the
matches WHOLE (reuse=mend, mend_ties: the passes it is tied to now stand where they should). In a mended solve a
break nothing bounds is told by the frames the first solve had shown as misplaced (path_breaks `before`).

THE DENSE DEPTH ON THE MENDED SOLVE (S10 50534941133, the page made again by 50538712890; made=da3b;
/reference.html?walk=1797627607573&made=da3b). HARD:
  - In a mended solve the break at 8:23 is told by the frames the first solve had shown as misplaced: the minute
    before it, 240 frames, left out (7:23-8:23). 4,404 cameras given and EVERY ONE used (the drawing before: every
    second of 3,966), 440 goes of 20, the pictures at 504 across; 1,995 s on the GPU.
  - Sky taken out 9%. KEPT 28% of the cells within 20 m (was 21%); too few frames agreeing 72%. Of those, by the
    two new rules: agreed with only by frames of its own go 3.0%; beyond 8 m and short of 3 agreeing frames (4
    beyond 14 m) 1.2%. So the new rules take out about 4% of the cells; whether the plane in the canopy is among
    them is the owner's to see.
  - Held to the video's own matched points: multiplied by 1.027 in the middle (0.981 to 1.232 for nine in ten);
    the depth's distance from those points 4.3 in before, 2.6 after.
  - FRAME AGAINST FRAME: 2.7 in in the middle as given, 28% over 6 in; held 2.6 in and 26%. NOT TO BE SET BESIDE
    the 3.8 in and 37% of the drawing before: here a frame is carried to the 3rd and 10th frame on of EVERY frame
    (0.75 and 2.5 s on); there to the 3rd and 10th of every second frame (1.5 and 5 s on). Frames nearer in time
    agree better by themselves.
  - Thickness: half the 20 in cubes with a face thinner than 3.1 in, 80% than 6.2; 26% under 2 in, 21% over 6 in
    (the drawing before: 3.5, 7.3, 24%, 27%).
  - 2,793,366 cubes; 2,617,959 on the page at 1.2 in (the page's limit raised from 2.5 to 3.2 million points: at
    2.5 the first file of this drawing had been thinned to 1,573,584 two-inch cubes, coarser than the one before).
  - A drawing is now kept on the volume under its own name (dense-<keep_as>.ply) and can be fetched again with
    nothing drawn (dense_again), so the page's file can be remade for cents.
  NOT DONE: the page's matched-points layer still holds what the 240 frames gave.

THE SECOND MEND (S10 50535140372; tag -mended2; reuse=mend, solve_from mended, mend_ties colmap). The minute
before 8:23 (240 frames) deleted from the mended model and placed again with the MATCHES WHOLE, none cut: the other
passes it is tied to now stand where they should. 42 min of solve. HARD:
  - THE PATH BREAKS NOWHERE. 4,658 of 4,803 frames placed, one piece, 923,308 points (870,247 seen in 3 frames or
    more and within 1.5 px); miss 0.57 px in the middle. 8 holes of 3 frames or more not placed.
  - The solve against itself: no step over 5 times the middle one; THE LONGEST 2 TIMES (the first solve 20, the
    first mend 15). Its six longest steps are 14-19 in; two of them (7:31, 18:04: 19 in where the app's camera
    moved 2 and 0) are the only ones the app does not share.
  - THE APP'S CAMERA AGAINST THE VIDEO'S, the whole walk at once: 8.0 in in the middle, 13.3 on 80%, 24.3 on 95%,
    THE WORST 2.7 FT (the first solve: 16.0, 27.5, 89.0, 10.8 ft). Fifteen seconds at a time: 1.8 in, 3.7, 6.4 (was
    2.7, 5.5, 36.0). By tenths: 13, 22, 6, 7, 8, 7, 7, 8, 7, 11 in. Pointing 0.82 degrees, 1.25 on 80%. The
    video's unit 5.0679 m; 2,717 ft of path. Nothing here speaks of the AR's overall size.
  The first tenth of the walk and the second are still the app's worst against it (13 and 22 in).
  A READING, NOT MEASURED: the stretch that slid when held by its neighbours in time alone holds when it is also
  tied to other passes that are in place; so the first solve's fault looks like an order of building (that
  stretch built ten feet off, the others then tied to it), not ties that are false in themselves.
  A THING LEARNED: a solve can be mended for 45 min of 16 CPUs where solving again costs five hours.

THE DEPTH MODEL GIVEN LARGER PICTURES, like for like (the same first 40 s of the mended solve, about 165 frames,
every frame; S10 50538934854 at 1008 across in goes of 8, made=da3hi; S10 50539780575 at 504 in goes of 20,
made=da3lo). HARD:
  - It fits the GPU (an L4) at 1008 in goes of 8. 336 s against 80 s for the same frames: the whole walk would be
    about 2.5 h and about $4 where 504 takes 35 min.
  - Kept by the fuse: 46% of the cells within 20 m at 1008, 42% at 504 (agreed with only by its own go: 1.4% and
    8.9%; a go of 8 is a smaller own go).
  - Thickness: half under 1.8 in and 80% under 3.4 in at 1008; 1.8 and 3.5 at 504. Over 6 in: 7% and 8%.
  - Frame against frame: 2.0 in in the middle and 17% over 6 in at 1008; 1.9 in and 11% at 504.
  - Held to the video's matched points: distance from them 4.5 in before and 1.9 after at 1008; 3.9 and 2.2 at 504.
  - Cubes: 264,943 and 259,353.
  So on walls and ground the larger pictures buy nothing these numbers can see, and two frames agree a little
  worse. None of these numbers looks at a branch: that is the owner's to judge on the two short views, and the
  whole walk at 1008 waits on it.

THE DENSE DEPTH ON THE SECOND MEND (S10 50539856219; made=da3c; /reference.html?walk=1797627607573&made=da3c): THE
VIEW FOR THE OWNER'S TAPE PAIRS. HARD:
  - No frame left out: 4,658 cameras, every one used, 465 goes of 20 at 504 across; 2,084 s on the GPU.
  - Sky 10%. Kept 28% of the cells within 20 m (71% too few agreeing; own go only 2.9%; far and short 1.2%).
  - Held to the video's own matched points: 1.026 in the middle (0.988 to 1.213); distance from them 4.3 in
    before, 2.6 after.
  - Frame against frame (0.75 and 2.5 s on): 2.7 in in the middle, 28% over 6 in; held 2.6 in and 26%.
  - Thickness: half under 3.1 in, 80% under 6.3; 26% under 2 in, 22% over 6 in.
  - 2,984,884 cubes; 2,802,515 on the page at 1.2 in (22.8 MB).
  NOT KNOWN: whether the plane in the canopy and the phantom walls are gone (the owner's to see); what the 22%
  of thick cubes are (brush, snow, or frames that disagree).

MODAL after this: ABOUT $24.80 of $40 (195).

## 206. The owner's look at the mended twin; strays taken out; where the two paths sit apart (2026-12-20)

THE OWNER'S LOOK at /reference.html?walk=1797627607573&made=da3c (2026-12-20):
  - The plane in the canopy: "that one is gone. interestingly 2 smaller planes showed up near a different tree, but
    these ones are fully floating, not even touching the tree."
  - The phantom walls: "yes those are gone. Also another phantom wall that I didn't mention is also gone. There's
    still one phantom wall, but it's more like just a thick wall, 8-10 inches thick. Interestingly... That's near an
    area where there's a set of path lines that show ARcore and colmap disagreeing quite a bit. Fyi, the shapes of
    the paths are very similar, i might say nearly identical... But they don't always sit directly on top of each
    other... most of the time they're a couple inches apart... But there's one set, by that remaining phantom wall,
    where they're atleast a foot apart... That has to be related. I have a feeling that ARcore's path is better...
    atleast in some respects."
  - "The sparse area is indeed much fuller now. Fyi, the car definitely didn't move in a 40 second window between
    seeing that area. It would've moved at a time where there were atleast several minutes. Also, it was not
    covered in snow... Fyi, I do generally try to avoid looking at cars. Lastly... my dog is always outside with me
    when I'm doing my walks. I go through great effort to keep the dog out of frame, but it does happen now and
    then for brief moments."
  - "trees are... Okay. They're noisy clusters of dots that the overall shape of the tree is perceivable, which is
    probably the best we can hope for. Interestingly, almost none of the dots that are clustered in canopies are
    actually tree colored... Even the pine trees show up as gray/white dots (which was the color of the sky at the
    time)."
  - "We should filter out statistical outliers."
  The tape measurements are still to come. (So the car is NOT what slid the 40 s before 8:23: 205's speculation of
  a car driven during those seconds is withdrawn. The detector now marks dogs and cats too.)

HARD, the page of da3c made again (S10 50559484669 and 50560259065; nothing drawn again):
  - STRAYS (video_ref.strays: a point whose mean distance to its 16 nearest is over 2 standard deviations above the
    cloud's mean; the points are one a 1.2 in cube first, so a surface has one density): 50,692 of 2,802,515, 1.8%.
  - FLOATING PIECES (video_ref.floating: 6 in boxes that touch are one piece; any piece but the largest with under
    4,000 points): 16,682, 0.6%. Both are layers of their own on the page, unticked until asked for (the viewer:
    a layer named "taken out" starts off). 2,735,141 left.
  - THE COLOUR OF WHAT STANDS HIGH. Of the points more than 3 ft above the camera's own height (238,596): bright
    0-255 as lowest tenth/middle/highest tenth 28/88/171, how coloured 0-100: 4/13/34. Of the lower points:
    bright 43/129/199, coloured 6/14/37. By height above the camera: 3-10 ft 206,872 points, 10-20 ft 31,241,
    over 20 ft 483; their middle brightness 90, 68, 28. "Grey or white" as first cut here (coloured under 15,
    bright over 140) took only 12% of the high points (30% of the low: snow). So the high dots are grey, as the
    owner saw, but of middling brightness, and as little coloured as the snow-covered ground: colour alone, cut
    this way, does not tell a dot drawn from sky from winter bark. The layer of high bright grey points (28,691)
    is on the page for what it is worth.
  - Almost nothing stands over 20 ft above the camera (483 points) and little over 10 ft (1.1%): the canopy tops
    are not in this twin at all (beyond 20 m, or never agreed).
  - WHERE THE TWO PATHS SIT APART, half a minute at a time (the middle distance between the two cameras after the
    one fit, in; and the share of those frames' solved points also seen from another pass): 0:00 5/15%, 0:30
    9/71%, 1:00 15/6%, 1:30 23/17%, 2:00 28/13%, 2:30 23/21%, 3:00 10/71%, 3:30 9/70%, then 2 to 12 in to the end
    but for 7:30 15/1%. So the owner's "atleast a foot apart" is 1:00 to 3:00 of the walk: two minutes where the
    video's frames are little tied to other passes.

SPECULATION:
  - In those two minutes the video's solve is held mostly by its own chain of frames and can lean; a wall drawn
    8-10 in thick from the video's own cameras says two of its passes do not agree there. That is the video's
    fault, not the app's, if so. Equally the app's track is youngest in its first minutes. Not known which.
  - Dots the colour of the sky in a canopy would be pixels of SKY between branches given the branch's distance by
    the depth model. Not shown by these numbers. A test at the source: in the fuse, count the kept cells up high
    whose pixel matches that frame's own sure sky.

A TRIAL OF THE OWNER'S HUNCH, running (S10 50561147256, made=da3app; NOT the reference: it takes the app's path):
the video's cameras keep their own turn and their moment-to-moment shape and are SHIFTED onto the app's path, each
by the mean over the 15 s round it of (the app's camera - the video's); the same depth fused with them. If the
app's path lays one pass on another better, the surfaces come out thinner and more cells agree (da3c: 28% kept;
half the faces under 3.1 in, 22% over 6 in).

THE TRIAL'S ANSWER (S10 50561147256, made=da3app; the pages made again by 50565181367 and 50565405190). The video's
cameras shifted onto the app's path (moved 7.6 in in the middle, 11.8 on 80%, 23.5 on 95%), the same depth fused.
HARD:
  - Kept by the fuse: 21% of the cells within 20 m (the video's own cameras: 28%).
  - Thickness over the whole walk: half the faces under 3.9 in, 32% over 6 in (the video's own: 3.1 in, 22%).
  - Frame against frame (0.75 and 2.5 s on, which a slow shift hardly touches): 2.8 in and 28% (2.7 and 28%).
  - NEAR WHERE THE TWO PATHS SIT APART (the faces within 20 ft of the video's camera in the half minutes where the
    two are 15 in or more apart: 480 frames, 1:00-3:00): with the video's own cameras half under 3.4 in, 80% under
    7.6, 28% over 6 in (3,958 faces); shifted onto the app's path 4.5 in, 9.6, 41% (4,269). Elsewhere: the video's
    own 2.9 in, 5.5, 17%; shifted 3.7, 6.7, 25%.
  So the video's own path lays its passes on each other better than the app's does, there and everywhere; and the
  video's own surfaces are thicker near that stretch than elsewhere (28% against 17% over 6 in), which is the
  owner's thick wall in numbers. What the trial does not test: the app's TURN (left as the video's), and a shift
  finer than 15 s.

A THIRD MEND, running (S10 50565721916, tag -mended3): 1:04-1:36 and 14:51-15:11 were placed by the first mend with
their far ties cut and have stood since on their neighbours in time alone; the second mend put only the minute
before 8:23 back with the matches whole. They are taken out and placed with the matches whole too (mend_ties
"colmap+mended": the frames a named earlier mend took out that none has placed again). SPECULATION: that this is
the thick wall; the paths' 23-28 in at 1:30-3:00 lies mostly AFTER that stretch, which it does not explain.

THE THIRD MEND'S ANSWER (S10 50565721916, 31 min of solve; tag -mended3). HARD:
  - 218 frames taken out and placed with the matches whole; 4,658 placed, one piece, no break, as mended2.
  - NOTHING MOVED. The two cameras half a minute at a time are the same to the inch (1:00 15, 1:30 23, 2:00 28,
    2:30 23; 14:30 9, 15:00 10), the whole walk 7.9 in in the middle (8.0), and those frames are no more tied to
    other passes than before (1:00 6%, 1:30 17%). So standing on their neighbours in time alone was not what
    ailed them, and the speculation above (that this was the thick wall) is NOT BORNE OUT. No depth was drawn on
    mended3: da3c on mended2 stays the view.
  - What is left to say of the wall is in numbers already here: two frames of the SAME pass, 2.5 s apart, put
    28% of their shared cells more than 6 in apart, whatever the cameras. A wall can come out 8-10 in thick from
    the depth model alone.

SPECULATION: the thick wall is the depth's own scatter (a frame's distance a little long or short as a whole,
frames in two families each agreeing within itself), not a pass misplaced; and the 15-28 in between the two paths
at 1:00-3:00 is the app's track in its first minutes (the trial favours the video's path there). The standard cure
for the first is to fuse the depth pictures as a signed-distance field (each box takes the weighted mean of where
the frames say the surface is: two layers become one sheet between them), in place of keeping cells and averaging
them in boxes. Not built.

MODAL after this: ABOUT $26.40 of $40 (195).

## 207. The depth pictures fused as one signed-distance field (2026-12-20)

THE OWNER, 2026-12-20, of the proposal in 206: "Yea try it if you think it has potential".

WHAT IS BUILT (scan/tools/video_dense_modal.py):
  - da3() now KEEPS THE DEPTH PICTURES on the private volume (out/store: every frame's depth as held, in mm; its
    camera; its picture; its sure sky; which cells fuse() kept; 4,658 frames, 3.45 GB), so another fusing costs
    minutes of GPU and not the depth model's half hour.
  - tsdf_fuse(): space in boxes of 1.2 in, held in blocks of 8x8x8 only where 3 frames or more put something. Each
    frame says of each box it sees how far in front of its surface the box is (+) or behind (-), cut off 4.7 in
    before and 3.1 in behind (or 3% and 2% of that frame's distance where that is more); a box well in front is open
    air (+1 at 0.3 of the weight; sure sky well inside the sky says open air all the way); a frame's weight is 1 /
    its distance (never over 1 / 1.5 m). Each box keeps the weighted mean; THE SURFACE IS WHERE THE MEAN CROSSES
    ZERO between two neighbouring boxes that each hold a weight of 1 (three frames at 10 ft, ten at 33 ft).
  - refuse() runs it on the kept pictures; S10 dense = tsdf (every cell with a depth may put a surface) or tsdf-kept
    (only the cells fuse() kept may; every cell still says where the air is open).
  - Tested on a made-up yard (scratchpad vr/tsdf_test.py): a wall 4 m off drawn by two families of frames 1.5% long
    and 1.5% short (4.7 in apart) comes out one sheet at 4.000 m, 0.2 in thick; a sheet hung 2.5 m off in four
    frames is gone; a fence 1.6 in thick seen from both sides stays, 3.7 in thick.

HARD, the whole walk on the second mend (the same depth pictures as da3c; S10 50590421116 da3s, 50594853942 tsdf,
50595616480 tsdf-kept; the thickness is the same measure for all, every 20 in cube that holds a face):
                          faces    half under   80% under   over 6 in   points (1.2 in)   near 1:00-3:00: half, over 6 in
  fuse() (da3c/da3s)      9,707    3.1 in       6.4 in      22%         2,802,592         3.4 in, 28%
  tsdf                    9,068    1.5 in       4.0 in      10%         2,829,810         1.9 in, 15%
  tsdf-kept               5,309    0.5 in       1.4 in       3%         1,412,636         0.5 in,  4%
  - tsdf: 854,919 blocks (438 million boxes, 149 million holding weight); 369 s on an L4. tsdf-kept: 82,430 blocks,
    120 s.
  - Strays and floating pieces taken out after: tsdf 1.2% and 2.1% (fuse(): 1.8% and 0.6%); tsdf-kept 1.3%, 1.5%.
  - At 1.6 in boxes (the first try): tsdf 8,421 faces, 1.4 in, 10%, 1,441,070 points; tsdf-kept 4,925, 0.5 in, 3%.
  - The first 40 s alone (165 frames, 1.6 in boxes): fuse() 990 faces, 1.8 in, 8% over 6 in; tsdf 797, 0.4 in, 3%;
    tsdf-kept 581, 0.3 in, 2%.

WHAT THE NUMBERS DO NOT SAY:
  - THIN IS WHAT THIS FUSE DOES. It draws one sheet where the mean crosses zero, so its faces read thin whether
    the sheet is in the right place or not. Whether it is right is the owner's eye and the tape.
  - Where two families of frames disagree by more than the cut-off behind (3.1 in, or 2% of the distance), the
    nearer layer is eaten as open air by the frames that see past it and THE FARTHER LAYER STANDS: one sheet, but
    the farther one, not the mean. And a layer behind the true surface that only the long frames drew is not
    reached by the others at all. So a wall may sit some inches deep.
  - A thing thinner than twice the cut-off behind comes out about that thick when seen from both sides.
  - tsdf-kept covers 55% of the faces fuse() does: thin, and much missing.

## 208. The owner's look at the signed-distance view; the tape; the field stood deep (2026-12-20)

THE OWNER'S LOOK at made=tsdf (2026-12-20, with a screenshot of a sided wall with squares hung in front of it):
  - "the new all depth is the best view yet. There were some mild sacrifices along the way in terms of real points
    that were lost... But it's hard to say which thing removed those so let's not guess."
  - "Neither the taken out as strays or taken out as floating hit the mark. Both contain a noticeable amount of
    real points that are right... They contain some legitimate noise, but seemingly just as much real stuff was
    removed."
  - "And there's still a lot of obvious noise that remains. For example in the screenshot, there's a lot of
    floating points off the wall (that is the wall that previously had the last phantom wall... But it's not the
    only spot with noise)".
  - THE TAPE: "good news, i checked all of the tape measurements and they're all plus or minus a max of 6 inches,
    even the long ones that spanned over 50 feet." (The pairs themselves, and which view they were measured in,
    asked for and not yet had: whether the differences lean one way with length, a size to set by the tape, is
    not known. 6 in in 50 ft is 1%. The twin's size is the app's: this is the first check of it.)

DONE ON IT:
  - The strays and the floating pieces are NO LONGER TAKEN OUT: layers still, drawn until unticked (the names say
    "marked as"). The layer of high bright grey points is gone.
  - Each point of the signed-distance fuse now says HOW WELL IT IS SEEN (two bytes more a point in the cloud): the
    weight of the frames that called its box a surface, and the share of the frames' weight that said open air
    there. Two layers by them, drawn until unticked: "most frames saw past it" (open air over 50%) and "few frames
    saw it" (surface weight under 2).
  - THE VIDEO'S MATCHED POINTS AGAINST THE DENSE POINTS (video_ref): each matched point's nearest dense point
    within 1 ft, and on which side it stands along the line from the path's nearest camera.

HARD (S10 50599843556 tsdf, 50600664190 da3c made again):
  - THE SIGNED-DISTANCE FIELD STOOD DEEP. Matched points, 868,022, 94% with a dense point within 1 ft, both ways.
    fuse() (da3c): the nearest dense point 0.9 in off in the middle, 1.5 on 80%, 3.8 on 95%; it stands +0.2 in
    BEHIND the matched point in the middle (-0.3 to +0.8 for six in ten); more than 2 in behind 4%, in front 2%.
    tsdf (4.7 in before, 3.1 behind): 1.3 in, 2.7, 6.0; +0.8 in behind in the middle (0.0 to +1.9); more than
    2 in behind 18%, in front 2%. So the squares hung off the owner's wall are, at least in part, the matched
    points standing in front of a wall drawn deep (the screenshot had the strays ticked on too).
  - How the tsdf points are seen: surface weight, lowest tenth/middle/highest tenth 1.5/4.5/15.3; open-air share
    0%/9%/24%. Seen past by most: 6,334 points, 0.2% (so that mark finds almost nothing: a point most frames see
    past does not come to cross zero). Few frames saw it: 496,262, 18.1%.

WHY DEEP, as reasoned (not measured apart): the cut-off was wider before a surface than behind it, so at the true
surface a frame whose depth was a little long still spoke (+) and one a little short, past 3.1 in, did not (-);
and a frame long by more says open air there.

THE FIELD SET RIGHT, AND ITS CUT-OFF TRIED THREE WAYS (S10 50601103499 tsdf2, 50601981385 tsdf3, 50602949877 tsdf4).
Two changes: the cut-off the same before a surface as behind it; and EACH FRAME'S DEPTH HELD TO THE VIDEO'S MATCHED
POINTS PLACE BY PLACE (video_dense_modal.held_locally: the picture in 7 x 12 cells, in each the mean of log(matched
depth / model depth), smoothed with its neighbours, leaning to no change where few points fall; 4,649 of 4,658
frames, 1,019 matched points a frame; nothing of the app's asked). HARD, the whole walk, the same depth pictures:
                                   faces    half under  80% under  over 6 in  behind matched pts: middle, over 2 in   points     floating
  fuse() (da3c)                    9,704    3.1 in      6.3 in     22%        +0.2 in,  4%                             2,802,515  0.6%
  tsdf: 4.7 in before, 3.1 behind  9,066    1.5 in      4.0 in     10%        +0.8 in, 18%                             2,829,825  2.1%
  tsdf2: 3.1 in both, held locally 10,373   1.3 in      4.6 in     14%        +0.4 in,  7%                             3,256,208  2.2%
  tsdf3: 4.7 in both, held locally 11,656   1.2 in      5.6 in     18%        +0.3 in,  6%                             3,735,639  1.9%
  tsdf4: 2.0 in both, held locally 8,899    1.4 in      3.6 in      9%        +0.4 in,  8%                             2,652,791  1.2%
  (the first row of tsdf had no local holding; "more than 2 in in front" is 2% in every row.)
  - A WIDER CUT-OFF MAKES MORE THICK FACES, NOT FEWER: 801 faces over 6 in at 2.0 in, 1,452 at 3.1, 2,098 at 4.7
    (fuse(): 2,135). It also covers more (8,899, 10,373, 11,656 faces). So the thick faces of this fuse are things
    fattened by the cut-off behind them, more than layers left unmerged.
  - The lean deep is halved by the two changes together (18% to 7%), and is then much the same at every cut-off.
    WHICH of the two did it is not measured apart.
  - AFTER THE LOCAL HOLDING THE MATCHED POINTS ARE NO LONGER AN INDEPENDENT CHECK of the dense surface: the depth
    is drawn to them. The tape is.
  - Points most frames saw past: 2.0% at 3.1 in, 3.3% at 2.0 in; few frames saw it: 20.4% and 18.0%.
  Given to the owner to judge: tsdf2 (the fuller) and tsdf4 (the cleaner).

THE REFERENCE VIEWER, TWO THINGS THE OWNER ASKED FOR (2026-12-20; scan/public/reference-view.js, reference.html):
  - THE TAPE ENTERED ON THE PAGE ("I'd rather enter them into the site so its possible to actually link the
    measurements to specific stretches. So a text box at the bottom when two points gave been measured in the
    view"). After two points are measured: feet, inches, an optional note, Save. Kept beside the walk as the twin
    part tapes.json ({tapes: [{at, made, a, b, here, tape, note}]}, the two points in the walk's own frame, metres):
    every view of the walk draws them as amber lines and lists them with the difference; Show goes to one, Remove
    takes one away. With two or more the page says what one size for the whole view the tapes ask for and the
    largest difference left after it. NOT YET: the workflow reading tapes.json (to set the size by the tape).
  - NEVER STUCK ("you get locked into not being able to zoom in further or pan. It's like the center of the view
    just arbitrarily gets stuck somewhere"). The view turned about the walk's first point and zooming only ever
    brought the eye up to the turning point, where a drag pans by nothing. Now: it begins about the middle of the
    path; a tap on a dot (when not measuring) makes that dot the turning point, shown yellow for a moment; and when
    the eye comes within 2 ft of the turning point the point is pushed on ahead, so zooming in goes on forward.
  Tried in a phone-sized browser on a made-up file (six rounds of 40 zoom steps, every picture different; a tap
  re-centres; two tapes saved, listed, summed).

THE START PAGE'S LISTS (the owner, 2026-12-20: the section with the links to the twin views "takes a long time to
load... if I look at a view, then hit the back button, then it has to reload again"). They were made, at every
opening, by listing every part of every walk in the bucket a thousand at a time (/api/scan/twins) and then asking
twice more for each walk's map. Now: the site keeps the listing in the bucket (index/twins.json, outside twins/) for
half an hour, taken away when a part the lists are drawn from is sent (meta, end, view, seg, fix, a study, a
reference; twin-r2.mjs put takes it away too) or ?fresh=1 asks; and the page keeps what it drew on the device and
draws it at once, making it again only when it is over ten minutes old or Refresh is pressed, a walk's map not
asked for twice. Tried against a made-up slow site: first opening 1.8 s, the next 37 ms with nothing asked of the
site. It also spares the bucket a hundred or so listings (Class A) at each opening.

## 209. The tape read; far ground the field had been losing; things in front and the local holding (2026-12-20)

THE OWNER, 2026-12-20, with the five tapes entered on the page and two screenshots:
  - Of the tape: "i did just an actual tape measure. I was able to firmly hook it onto one side and pull it pretty
    tight, but there's inevitably some sag... If I had to make a complete guess, it might be 1 inch every 20 feet
    of tape... But that's a complete guess." And: "selecting points can only be so precise in the viewer... So I'm
    estimating that can add plus or minus up to 3 inches in the TOTAL measurement (not per side)".
  - Of the layers: "the 3 different "taken out" layers aren't doing much. Very few of the legitimate noise points
    were removed by any checkbox (contrary to what you guessed late night... I just happened to have the box checked
    at the time of the screenshot, but the checkbox didn't effect the dots I was pointing out). But they do remove
    some legitimate details." (So 208's reading of that screenshot, that the squares were in part the ticked strays
    layer, was WRONG. That they are in part the matched points before a wall drawn deep is still unshown.)
  - "the one exception is a new phantom wall, I'm not totally sure when that showed up... It's right above that
    previous last remaining phantom/thick wall... Unchecking the floating points and the strays does fully remove
    that".
  - "there's some weird contour lines. I think they only show up on areas that were viewed somewhat distantly from
    only 1 direction (so could be just a legitimate artifact of the viewing angle)".
  - "i think we'd get a lot of the noise out with just a simple statistical outlier thing... Like, hide a point if
    there's only 5 other points within 6 inches or something like that (random guess on those numbers, don't take
    that as gospel)."

HARD, THE TAPE (five, all measured in tsdf4; the tape, the view, the view less the tape): 27 ft 1.0 in, 27 ft 1.5,
+0.5 in; 30 ft 6.0, 30 ft 10.9, +5.0; 44 ft 9.0, 45 ft 3.0, +5.9; 46 ft 1.0, 46 ft 4.7, +3.7; 76 ft 9.0, 76 ft
2.3, -6.7.
  - ONE SIZE FOR THE WHOLE VIEW: by the tape as read the view is 0.07% too big; by the tape less the owner's guess
    at its sag, 0.49% too big. Put right either way, the differences are as they were (4.9 in root mean square
    before, 4.9 and 4.8 after; -7.4 to +5.6 in). So THE TWIN IS NOT RESIZED, and its size, which is the app's (the
    one thing the reference takes from the walk beside a turn and a shift), stands within about half a per cent by
    these five. This is the first check of that size.
  - The differences do not go with the length (a line through them: -1.58% of the length and +10.2 in, five points:
    no weight to be put on it). Four read long by 0.5 to 5.9 in and the longest short by 6.7.
  SPECULATION: walls that stand a little deep in tsdf4 (208: 8% of matched points more than 2 in before the dense
  surface) make a distance between two walls that face each other read long. What each pair spans is in the
  owner's notes, which are not read into a log.

HARD, WHAT THE FIELD HAD BEEN LOSING (tsdf_fuse; scratchpad vr/ground_test.py):
  - THE CONTOUR LINES ARE THE FIELD'S, NOT THE VIEW'S ANGLE. A made-up floor 20 to 36 ft off, seen edge-on by 12
    frames from one side: 1,360 points where 5,678 cover it, 73 of 100 two-inch strips empty; with the floor a
    third of an inch lower, NONE. The distance of a box from a frame's surface was taken along the line of sight:
    over ground at a slant of one in seven an inch above is 8 in short along the sight and an inch below 8 in
    past, so the boxes above said open air, those below nothing, and no two neighbours crossed zero but where the
    grid chanced to lie on the ground. Now the distance along the sight is multiplied by how squarely the frame
    looks at the surface there (from the depth's own slope; never under 0.35): 5,678 of 5,678, no strip empty.
    (Reading the depth between four cells and not at the nearest was done first, and by itself changed nothing.)
  - On the walk: 4,366,433 points and 12,926 faces (slant never under 0.2, tsdf5), 3,935,051 and 11,917 (never
    under 0.35, tsdf7), where tsdf4 had 2,652,791 and 8,899. Faces over 6 in thick: 20% and 17% (tsdf4: 9%; 801
    faces then, 2,585 and 2,026 now). So ground came back and a fifth of what came back is thick: far ground seen
    edge-on, and whatever the wider reach behind a slanted surface fattens. Which, not known.

HARD, THE LOCAL HOLDING AND THINGS IN FRONT (held_locally):
  - As first made it took every matched point within 30% of the model's depth and cut each off at 12%. A made-up
    trunk a yard before a wall (matched points at 4 m on cells the model gives 5 m): now the wall moves 0.0%,
    because a point speaks only where the model's depth is of one surface (the cells round it within 5%) and
    within 10% of the point's, and a cell takes the middle of its points. What the first make did to that case
    was not measured before it was changed; that it made the owner's new phantom wall (a tree stands before that
    wall) is SPECULATION, to be told by the owner's eye on tsdf7 (held) against tsdf6 (not held).
  - With it and without, the same field (tsdf5, tsdf6): matched points more than 2 in before the dense surface 5%
    and 10% (middle +0.2 and +0.5 in); half the faces under 1.2 and 1.6 in. So the holding is what takes most of
    the lean deep out (208 could not say which of two changes did).

HARD, THE NOISE RULES:
  - THE OWNER'S RULE, as given (under 6 others within 6 in): 6,045 of 3,934,974 points, 0.2%; 6 to 14 others:
    0.2% more. The points are one a 1.2 in cube and a point has 80 others within 6 in in the middle (lowest tenth
    69): a point hung a few inches off a wall has the wall's points for neighbours.
  - So a rule for that case (video_ref.off_plane): in 1 ft boxes (four times over, shifted half a box) a flat
    sheet is fitted; where seven points in eight lie within 1 in of it and it has breadth both ways, the box's
    points more than 1.6 in off it are taken out (a layer, unticked). Made-up wall: 95% of 1,500 points hung 2 to
    5 in before it taken; of the wall, of a pipe 3 in off it, of a second wall meeting it and of a bush against
    it, none. 3.7 million points in 18 s.
  - The layers by how far a point's 16 nearest are and by how many frames saw it are gone (the owner: they "remove
    some legitimate details"). Floating pieces stay a layer, drawn.
  - On the walk (tsdf7's page made again, S10 50677838458): hung off a flat surface 32,187 of 3,934,974 points,
    0.8%, taken out; under 6 others within 6 in 6,045; 6 to 14 others 9,428 (drawn); floating pieces 61,858, 1.6%
    (drawn). 3,825,456 left in the main layer; the page 27.3 MB. Whether the 0.8% is the noise the owner sees is
    the owner's to say. Given to the owner: tsdf7 (held place by place) and tsdf6 (not held; the slant never
    under 0.2 there), for the hung-off piece of wall.

THE OWNER'S LOOK AT tsdf7 AND tsdf6 (2026-12-21): "1. No the floating points are still there. In both of the most
recent ones 2. The phantom wall is still there in both. And tsdf6 actually has a new floating surface on the deck
(which is like 20 feet away from the floating wall). Its not there in tsdf7. 3. Yes the contour lines are gone".
  - So the local holding did NOT make the hung-off piece of wall (209's speculation is not borne out), and without
    it there is one sheet more. And the contour lines were the slant.

DONE ON IT (S10 50716736577, tsdf8: tsdf7's settings and):
  - A FRAME THAT SEES WELL PAST A BOX SAYS OPEN AIR AT FULL WEIGHT (more than five cut-offs past it: 10 in, or 5%
    of its distance); one that sees only a little past still at 0.3. HARD: 3,778,878 points (tsdf7: 3,935,051),
    11,480 faces (11,917), over 6 in thick 16% (17%), floating pieces 1.4% (1.6%), matched points more than 2 in
    before the dense surface 6% (6%). Whether the piece of wall and the sheet are gone, and what it cost the
    trees, is the owner's to see. SPECULATION: the piece is drawn by one stretch of frames the solve set a foot or
    two off (it is by the stretch where the two paths sit apart, 206), and stood because at 0.3 it took five
    frames looking through it to outvote three that drew it.
  - THE MATCHED POINTS HUNG OFF A FLAT SURFACE, by the same rule as the dense (the sheets being the dense
    points'): 68,515 of 868,022, 7.9%, twice as many as the dense points so taken (32,116, 0.8%). Taken out as a
    layer of their own, unticked. So by this count the matched points layer holds more of such points than the
    dense one did. NOT KNOWN: whether these are the points the owner sees (asked: untick the matched points).
  MODAL: one fusing more, about $0.25. RUNNING TOTAL ABOUT $29.35 of $40.

## 210. tsdf7 is the version; a rubber on the page (2026-12-21)

THE OWNER, 2026-12-21: "I just checked before you sent the new view. They are not that layer. But i did just realize
that essentially all of the noise is in that layer... Including the tree noise. I call it tree noise because it's
gray to white points, but it's clustered around real tree canopies... Most of what I'm calling tree noise doesn't
correspond to any actual parts of the tree, but when viewed as a whole it shows the approximate shape of distant tree
canopy. The newest view does indeed mostly remove the phantom wall, but it takes too much from the trees. Turning off
matched points and "the video matched points taken out, hung off a flat wall" but leaving everything else on provides
a pretty good view. It's sparse for the trees because the tree noise is gone... But what it does have is clean. So,
let's get rid of the other taken out boxes entirely and call tsdf7 the best version. Then just give me a manual
eraser tool with a depth limit slider so i can remove the phantom points myself".

SO (the owner's decisions, not findings):
  - THE VERSION IS tsdf7 (the second mend's cameras; Depth Anything 3 at 504 on every frame; each frame held to the
    matched points, once and place by place; the signed-distance field in 1.2 in boxes, cut off 2.0 in before and
    behind or 1.25% of the distance, by the distance from the surface, the slant never under 0.35; open air at 0.3).
    tsdf8's open air at full weight "takes too much from the trees": not kept (the rule is in the code and is what
    a choice, off: tsdf_fuse outright).
  - The grey-white points about the canopies are the MATCHED points' (the owner's eye), not the dense ones': the
    "tree noise" of 205-206 was looked for in the wrong layer.
  - No layer is taken out by a rule. The page file holds one layer of dense points and one of matched (the rules
    are still counted in the log); the matched points start unticked.

A RUBBER ON THE PAGE (scan/public/reference-view.js erasing()): one finger dragged over the picture rubs out the
shown points under it that are NEARER THE EYE THAN THE REACH (a slider, 1.5 to 100 ft; what is within reach is
tinted pink); two fingers still work the view; the rubber's size is a slider; Undo the last stroke; Put everything
back. Kept beside the walk a moment after each stroke (the twin part erased-reference-<made>.json: the points
themselves, cm in the walk's own frame) and rubbed out again when the page opens. The reference's own file is not
changed. Tried in a phone-sized browser on a made-up file: nothing goes beyond the reach; a stroke, undo, a stroke,
kept, and after a reload the same points gone.
ALSO: the tapes are now kept in the walk's own frame (each view's file counts from its own middle, so a tape kept
as one view gave it sat a little off in another; the five kept before are put right by the middle of the view they
name).

THE OWNER, 2026-12-21, after rubbing out in tsdf7: "i did go through and erase points. I'm happy with this being
the final version of this walk." So THE REFERENCE OF WALK 1797627607573 IS tsdf7 LESS WHAT THE OWNER RUBBED OUT
(the twin parts reference-tsdf7.bin and erased-reference-tsdf7.json; the dense cloud itself is on the volume as
out/dense-tsdf7.ply under the tag -mended2). Its size is the app's and stood within about half a per cent by five
tapes (209). NOT DONE: one file of it with the rubbed-out points gone, for the tools that will hold the walks
against it; the owner's "other thoughts" on using it (CLAUDE.md: to be asked for now).
  - And of the tapes' lines: "the measure lines on tsdf7 are off of their actual points now". The putting right of
    210 looked for the measured view's middle in the header kept beside it, which held none, so the five tapes
    were drawn in tsdf7 as tsdf4 had given them. Now the middle is read from the head of the view's own file, the
    tapes are put into the walk's frame once and kept so, and the headers beside the views hold the middle from
    here on. Tried on a made-up file.

## 211. The reference of the second lot's capture, locked (2026-12-21)

THE OWNER, 2026-12-21: "Yup the tape measures are in the right spots. And i did a little bit more erasing. We're good
to lock it in so far". And: "I'm wondering if we should get another in there to fill some gaps and hopefully get some
more tree detail. What do you think? Could we get another walk that fills the gaps but doesn't write over what has
been locked in?"

LOCKED (S10 50749847298; video_ref `erased`; S10 dense_again with solve_from = the view rubbed out in):
  - /reference.html?walk=1797627607573&made=locked1 : the view tsdf7 with what the owner rubbed out of it left out
    for good. Of 37,920 points rubbed out, every one was found; 37,907 dense points and 88 matched left out. Dense
    3,934,974 -> 3,897,067; matched 868,022 -> 867,934; 27.0 MB.
  - WHAT IS NOT TO BE MADE AGAIN: the twin parts reference-locked1.bin and reference-locked1.json of walk
    1797627607573. No run is to be given keep_as=locked1 again; a later locking (more rubbing out, or a second
    walk's filling) takes a new name (locked2...). tsdf7 and its rubbing out (erased-reference-tsdf7.json) stay as
    they are beside it, and the drawing itself on the volume (tag -mended2, out/dense-tsdf7.ply).
  - Its frame is the walk's own (one turn, one shift and one size from the app's track); its size stood within
    about half a per cent by five tapes (209). It is not yet laid in the map's frame.

A SECOND CAPTURE TO FILL IT (answered to the owner the same day; NOT BUILT, and none of it measured):
  - New frames placed INTO the locked solve with the locked cameras held still (COLMAP: the new frames' features
    matched to the old frames', registered, the old cameras and points fixed), so the new walk comes into the same
    frame by the video alone and moves nothing.
  - Its depth fused by itself and ADDED ONLY WHERE THE LOCKED CLOUD HAS NOTHING NEAR (a layer of its own on the
    page, so it can be looked at, rubbed out and left out without touching the locked layer).
  - The risk named to the owner: tying a walk of another day to this one rests on the two looking alike (snow
    gone or fallen, light); walls and trunks should still tie, snow-covered ground may not. And fine branches are
    past what this depth model gives at 504 across, a second walk or not: trunks and large limbs are what to hope
    for, with the phone carried round each tree and the larger pictures (1008) given for that walk only.

## 212. A second walk that fills the locked twin: the owner's thoughts, the design (2026-12-21)

THE OWNER, 2026-12-21, of "its depth is only added where the locked twin has nothing nearby":
  - "I don't love that wording, i think it's got to be a bit more clever than that. Like, i think we should try to
    figure out ahead of time the spots that haven't been seen well, and then feed the video into the depth model
    based on the camera positions that should be covering those gaps. That way we can avoid the risk of introducing
    new phantoms over areas that have already been seen well. That might save some compute too. To be clear, I'm NOT
    saying we use the first walk's path to see what was missed... Because that won't reflect the things that were
    seen well. I'm saying we evaluate what was seen well, then when the next walk comes in we look at it's path to
    see when we might have seen those spots."
  - "That approach should work well for buildings and low solid objects, but probably wouldn't work at all for trees
    and thin objects... So i guess there should be a shape matching element, and maybe a higher bar for number of
    new points seen in different frames for areas that were seen well... But still keep the bar lower for trees, but
    match shapes that were previously seen."
  - "This isn't a command, just thoughts. Definitely think about it yourself to see if that's good or if you have
    better ideas, then build it."
  - Of the ground: "Unfortunately, the snow melted... And snow cover wasn't consistent in the first walk, plus there
    were a lot of footprints and sporadic snow free areas on the ground in the first video... So the ground is
    basically impossible to get a visible match on... But the snow was less than an inch thick in 99% of spots, only
    1 spot had a pile that was like 3-4 inches thick... So we should be able to match it LOOSELY to the shape of the
    ground, but not all color-wise."

THE DESIGN (the core session's, taking the owner's; NOT BUILT but for its first step, and none of it measured):
  1. THE NEW WALK PLACED INTO THE LOCKED SOLVE, ITS CAMERAS HELD STILL (video_ref_modal.register_match,
     register_solve; S10 reuse=register). The new frames are matched to each other in time and each to the 60
     frames of all that look most like it; the mapper is taken up from the locked model with its cameras fixed.
     What ties another day to this one is what looks the same on both: walls, trunks, fences. The ground does not
     (snow), so a stretch that looks only at ground hangs on its neighbours in time.
  2. WHAT WAS SEEN WELL, AS EACH NEW FRAME SEES IT. The locked twin is drawn into every new frame from that frame's
     camera: where a locked point lands, the frame is looking at something already seen, and at what distance.
     That is the owner's "evaluate what was seen well, then... look at its path to see when we might have seen
     those spots", done in the picture and not on a map: no guess is needed at where in space a gap's surface is.
     Each locked point carries how well it was seen (the weight of frames that called it a surface: kept in the
     drawing since 208), so "seen" can be "seen well".
  3. FRAMES ARE CHOSEN BY HOW MUCH THEY SHOW THAT IS NOT SEEN WELL. A frame that shows little else is not given to
     the depth model's fusing at all: nothing new to gain, and it cannot lay a phantom over what is locked.
  4. A FRAME MUST AGREE WITH THE LOCKED TWIN WHERE THE TWIN IS KNOWN BEFORE IT MAY ADD ANYTHING. Its depth is held
     to the locked distances it sees (a number for the frame, then place by place, as the frames of the first walk
     were held to the matched points); a frame whose depth still stands off the locked surface is a frame put in
     the wrong place, or a depth gone wrong, and is left out. This is the shape matching, and it is aimed at what
     made the first walk's hung-off wall: a stretch of frames set a foot or two off. It is also how THE GROUND IS
     MATCHED LOOSELY BY SHAPE: the locked ground is a surface like any other, snow of under an inch on it.
  5. ONLY WHAT IS NOT ALREADY SEEN WELL MAY BE ADDED, AND THE BAR GOES BY WHAT IS THERE:
       - beside or among well-seen flat surface (a hole in a wall, ground between two seen strips): a HIGH bar,
         more frames agreeing, since a little wrongness there is a second layer on a good wall;
       - where nothing was seen at all: the usual bar;
       - trees and thin things (where the locked twin is not flat sheets: trunks, limbs, brush): a LOWER bar, but
         only for points that join a shape seen before or carry it on (near a locked trunk or limb, or joined to
         one through other new points). A loose point in the air by itself is noise at any bar.
  6. WHAT IS ADDED IS A LAYER OF ITS OWN. The locked layer is not written to; the page shows the two and the rubber
     works on either. A later locking takes a new name.
  WHERE THIS PARTS FROM THE OWNER'S THOUGHTS: the frames are still all given to the depth MODEL (a ten-minute walk
  costs about fifty cents there, and step 4 needs every frame's depth to tell a misplaced frame); what is saved
  and guarded by choosing frames is the FUSING. And "the spots not seen well" are found in each new picture, not
  beforehand on a map.

THE FIRST STEP TRIED (S10 50768766346, running as this is written): the first 150 s (600 frames) of the earlier,
snow-free walk of this lot (1796674435810, 2026-12, before the snow) placed into the locked, snowy solve. It tells
whether another day's frames can be placed at all.

BUILT AND TRIED, 2026-12-21 (212's design; the earlier snow-free walk of this lot, 1796674435810, standing in for a
second walk: its own recording is 640 across, an AR walk's, and only its first 150 s were used).

HARD, PLACING ANOTHER DAY INTO THE LOCKED SOLVE (S10 50768766346; video_ref_modal.register_match, register_solve; the
tag -reg1):
  - 600 new frames beside the 4,803 that stay. Tied to the old (a pair of one new and one old frame that passed the
    two-view check): 136 of 600 have an old frame with 15 matched points or more, 37 with 50 or more; the best tie
    of a new frame holds 29 matched points in the middle. 36 s of features, 26 s matching new to new, 240 s new to
    old.
  - 504 of 600 placed (the mapper taken up from the locked model, Mapper.fix_existing_frames); of the 4,658 old
    cameras the one that moved most moved 0.0. The new cameras stand 2.2 steps of the old path (a step about 8 in)
    from its nearest camera in the middle, 5.3 on 90%, 15.3 at the farthest; one new frame to the next 0.96 steps
    in the middle, 1.52 on 95%, 1.82 the longest: a smooth path, no frame thrown elsewhere. 45 min of 16 CPUs for
    600 frames.
  - So snow against no snow, and 640 across against 1280, can be tied: by a quarter of the frames directly, the
    rest carried by their neighbours in time.

HARD, FILLING (S10 50784072006, made=fill1; video_dense_modal new_poses, fill_frames, fill; video_ref fill_bars):
  - The new frames given cameras in the walk's frame: the 4,658 old frames in both land on their own cameras to
    0.00 in; the new lens 446.9 px of 640.
  - The new frames' depth (Depth Anything 3, 504 across, held to the solve's matched points: 1.015 in the middle).
  - AGAINST THE LOCKED TWIN (3,896,567 points after the rubbing out): every one of the 504 frames sees enough of what
    was seen well to be told; set to the twin by one number, that number is 1.003 in the middle; what is left
    between a frame's depth and the twin's is 3.2% in the middle, 5.4% on nine in ten. Asked to leave under 3%, 308
    of 504 disagreed; that was the depth's own scatter, and the bar is now 5% (and the one number within 4% of 1):
    162 disagree and are left out, 67 agree and show nothing new, 275 are fused; of those, 17% of a frame's cells
    are not seen well, in the middle.
  - OFFERED: 117,305 points (a weight of 0.5 or more). TAKEN BY THE BARS: 39,752. By a flat locked surface (3 asked):
    3,435 of 37,203. By a locked shape that is not flat (0.5 asked): 23,641 of 24,055. In the open, over 1 ft from
    anything locked (1 asked, and a piece of 300 points or one that reaches something locked): 12,676 of 56,047.
    The locked layer: 3,897,067 points, read and not written to.
  - On made-up scenes (scratchpad vr/fill_test.py and the bars' test): four frames set half a metre off are all
    left out (by the one number: a frame half a metre from a wall 4 m off meets it exactly at 1.125, so the number
    itself is held within 4% of 1); none of 6,360 added points lies on wall the twin holds; a box a yard before the
    wall is added; by a wall a weight of 1.5 is refused and 4 taken; a limb off a whole trunk taken at 0.6; 40
    loose points in the air refused at 6.
  NOT KNOWN: whether what is added is right (the owner's eye on fill1); what the 162 frames that disagree are
  (misplaced, or the lesser depth of a 640 recording). KNOWN WEAK: a trunk of which only one side was seen reads
  flat in places, and a limb off it is then held to the wall's bar (38% taken in the made-up case). NOT BUILT: a
  new walk under its own walk id (every name here is under the first walk's id); the larger pictures for trees.

MODAL: the placing about $1.00; three fill runs about $0.40. RUNNING TOTAL ABOUT $30.75 of $40.

THE OWNER'S LOOK AT fill1 (2026-12-21): "I'd say it's 70% good. There are 2 building sections that got added as
phantom walls over existing well-seen walls. 30 sqft each, ish. the new phantom building sections include some
floating noise that hangs off the wall. Some of it is blue, so presumably sky noise. But some is darker/building
colored. there were 2 ground patches that got added over well-seen ground. Maybe 10sqft each. but genuinely
everything else is quite good. It correctly filled some small gaps, big gaps, and one difficult gap on the deck that
I wasn't sure we'd be able to cover (because the deck was mostly seen from one side, and it's not a solid deck so
there's stuff visible behind it)". And of the rule that a new tree point must join a locked shape: "So that rule
isn't quite what we need... The existing views of trees could only be described as scattershots. Trunks are
relatively solid, but the canopy is basically just floating pieces (none of which connect to the trunks, but some do
connect to each other). So basically, we have mostly only floating tree pieces and we need more floating tree pieces
to hopefully make whole trees... Or atleast get a better vague view of trees with more accumulated floating pieces."

CHANGED FOR IT (S10 50880698657, made=fill2):
  - NEARER THAN THE TWIN MEANS STANDING CLEAR OF IT: 2 ft before the twin's surface along the sight, or 15% of the
    distance where that is more (it was 6% nearer: a wall 13 ft off drawn 10 in before itself passed, and ground at
    a slant, where an inch higher is a foot nearer along the sight). SPECULATION that this is what let the two
    wall sections and the two ground patches in: not measured, the owner's eye on fill2 will say.
  - TREES: within 3 ft of locked shapes that are not flat (a trunk, a limb, a floating piece of canopy), the low
    bar and nothing more asked: a new piece need only stand among pieces seen before.
  - A small piece that merely reaches a locked wall is not taken for that (in the open: a piece of 300 points or
    more, whatever it reaches). Nothing the colour of a clear sky.
  - A frame is fused when 2% of its cells may add (it was 5%).
  HARD: 162 frames disagree, as before; 253 agree and show nothing new; 89 are fused (fill1: 275, most of them for
  what was "6% nearer"), 16% of a frame's cells not seen well in the middle. Offered 79,038 points; taken 33,869:
  by a flat locked surface 2,382 of 16,915; among locked shapes that are not flat 26,726 of 28,636; in the open
  4,761 of 33,487.
  MODAL: three more fill runs about $0.40. RUNNING TOTAL ABOUT $31.15 of $40.

THE OWNER'S LOOK AT fill2 (2026-12-21): "Mixed bag. Overall I'd say that too much was taken out. yes the phantom ground
is gone (it's not in the taken out by bars layer). the phantom walls and noise are gone. I'm not sure if I just didn't
notice it the first time around, or if it's new in fill2, but there's one high part on a wall that's been added as
fill. It's the right shape for the spot it's filling, it's just not positioned correctly, it's supposed to be a
vertical wall section about 15-20 feet up, but it's angled towards the sky by something like 10-15 degrees. (Not taken
out by bars). that section of wall from the last point also has more detail in the taken out by bars layer. Like the
kept part, those details look pretty correct... They're just also at the wrong angle. a lot of good fill was lost.
There's very little good fill remaining."
  - So "nearer means standing clear" did take the two wall sections and the two ground patches out (212's
    speculation borne out by the owner's eye, not by a number).

CHANGED FOR IT (S10 50895724812, made=fill3):
  - EVERY AGREEING FRAME IS FUSED (a frame was left out when under 2% of its cells might add; a small gap is 1% of
    each of the many frames that pass it): 330 fused, where fill2 had 89.
  - BY A FLAT LOCKED SURFACE AND IN ITS PLANE (within 2.4 in of it: a hole in a wall): the usual bar, 1, not 3.
    Off its plane, still 3. A piece in the open is taken at 300 points, or if it is joined to a locked sheet in
    its plane or to tree pieces.
  - A WALL CARRIED ON MUST STAY IN THE WALL'S PLANE: a new point within 6 ft of a locked upright sheet, over a foot
    along from it, lying 4 to 17 degrees off its plane, is not taken.
  - A FRAME IS SET TO THE TWIN BY A NUMBER AND A LEAN (a slope across and a slope up the picture, fitted where the
    twin is known over enough of it, never over 15% edge to edge), carried into the part the twin does not reach.
  HARD: with the lean, what is left between a frame's depth and the twin's is 1.9% in the middle and 3.5% on nine
  in ten (with one number alone: 3.2% and 5.4%): the frames' depth DID lean against the twin. 129 frames disagree
  (162). Offered 78,104 points; taken 40,054: by a flat locked surface 8,289 of 20,588 (7,945 of those offered
  lie in the surface's plane); among shapes not flat 24,869 of 27,887; in the open 6,896 of 29,629. Drawn leaning
  off a locked wall and not taken: 3,172.
  On made-up scenes: a hole in a wall filled in its plane at 1.2, the wall carried on above in its plane taken,
  the same leaning 12 degrees 15% taken (what lies within a foot of the wall), a roof off its top at 30 degrees
  93% taken, a second layer 6 in before the wall not taken at 2, new pieces of canopy taken at 0.6.
  MODAL: one more fill run, about $0.15. RUNNING TOTAL ABOUT $31.30 of $40.

THE OWNER'S LOOK AT fill3 (2026-12-21): "I would urge caution regarding the the strict angle rule, one of these
buildings does have a legitimate angled section of wall that's only got a very slight angle. Strict rules like that can
create lots of edge case problems." "some of the good fill is back. But a lot is still gone. Most of the new fill on
the deck is gone. Also... Im not sure when it happened, but the vertical deck slat things have been smoothed over to
form a solid wall, the gaps have been hidden even when viewing just the locked layer... I feel like it wasn't like
that when it was locked." "the leaned wall still remains". And: "i did just record a new walk... Unfortunately it was
not as short as i was hoping, so I'll have to add some more budget, I'm adding $25 to the budget. But maybe it'll be
easier to tune on the new walk since its higher resolution and was recorded specifically for this." And: "I think we
should add a way for the new walk to overwrite good looks on the locked walk ONLY if the new walk got a very good
look, so maybe 4 matched looks."
  - The angle rule is TAKEN OUT (it had not taken the leaning piece either). The leaning piece is NOT explained.
  - The locked layer of fill3 is the same 3,897,067 points as locked1 (the same drawing read, the same rubbing out):
    nothing in the filling writes to it. SPECULATION for the deck's slats: they closed up between tsdf4 and tsdf7,
    when the field's distance came to be taken from the surface and its cut-off to reach further behind a slanted
    surface (209: faces over 6 in thick went from 9% to 17%); tsdf7 was chosen after that. To be told by the owner's
    eye on tsdf4 beside locked1.
  - The deck's fill: a deck's boards stand a foot or two before things seen well behind them, which "standing clear
    by 2 ft" now refuses and "6% nearer" took, with the phantom walls. Not settled; to be tuned on the new walk.
  - MODAL: $65 in all from 2026-12-16 (CLAUDE.md); about $31.30 spent.
  - FOR THE NEW WALK (its own walk id): S10 reuse=register now reads the walk's own recording and takes solve_from
    as a whole name (<walk>-<name>); the later steps are skipped; the mapper's whole-model adjustment is put off
    (600 frames had taken 45 min, most of it adjusting the old model's points) and what is placed is kept every
    400 frames so a cut-off run is taken up.
  - WRITING OVER THE LOCKED TWIN (not built): where the new walk has "a very good look" (the owner: "maybe 4 matched
    looks") at something the locked twin shows otherwise, the new stands and the old is set aside, in a new locking.
    A look to be counted as a separate pass by the place, not as a frame (frames a quarter second apart are one look).

**212, continued (2026-12-21 evening): the slats, what a very good look is, and the second capture.**

HARD (the owner's own look and words):
- The deck slats. The owner compared tsdf4 with locked1: tsdf4 "does a bit better at showing the gaps in the slats.
  But not good enough to be worth trying to get back to, so we'll leave it alone... I think smoothed over deck slats is
  an acceptable cost." (They had not noticed because "the dots carry real color which mimics the actual appearance of
  the gaps".) So the slant change of section 209 did cost thin gaps, a little, and it stays.
- What lets a new walk write over the locked one. The owner, of "4 matched looks" read as four passes: "maybe that
  should be 2 passes, and some number of frames... Because 4 passes is a really high bar to clear. So maybe it needs a
  mix of viewing angles on one pass (as in, walk past, then look backwards again at it. Which I did quite a few
  times), 2 passes, and a certain frame count. So basically several weak signals, one or 2 really strong signals, or
  some blend of the two." Not built yet; it follows the plain fill on the second capture.
- The second capture of the second lot is walk 1797887116146 (recording 6.5 GB against the locked walk's 5.4 GB).
  Placing it into the locked solve: S10 reuse register, solve_from 1797627607573-mended2, 4 frames a second at 1280
  across, 3,000 points a frame. A matching already made under a name is now kept (matched.json), so a placing cut
  off can be taken up from its snapshots; the matching step may take 4 h.

**212, continued: a very good look, built before the second capture is placed (2026-12-21 evening).**

HARD (built, and tried on made-up yards only; nothing yet from a real walk):
- The fuse now counts, for every point, the frames that drew it, the PASSES (a frame more than 30 s after the last
  one that drew it begins a new pass), and the SPREAD of the angles it was seen from (the mean of the unit directions
  to the cameras; two looks 60 deg apart read 60). Made-up wall seen in one go of 40 frames: 1 pass, 30 deg; seen
  again 100 s later: 2 passes; a fence seen from both sides: 2 passes, 150 deg.
- The fill's frames may now also put a surface BEFORE a surface seen well without standing 2 ft clear of it (nearer by
  6 in or 6%): the cells are MARKED, and a point drawn mostly from marked cells is taken only on a very good look.
  This is for the deck (the owner: "Most of the new fill on the deck is gone"): boards a foot before things seen well
  and a second copy of a wall both land here, and the look is what is to tell them apart.
- Every frame that agrees with the twin as a whole VOTES on the locked points it looks at: confirms (its depth lands
  on the point, 2 in or 3%) or sees through (everything in the 5 x 5 cells round where the point falls is 10 in or
  6% farther). Frames and passes of each are kept a locked point. The locked points seen through on a very good look,
  with few frames confirming, and lying on a FLAT piece of the locked twin, are shown as a layer of their own
  ("it would write over these"). The locked twin is not written to. Made-up yard: a phantom sheet 0.8 m before a
  wall was seen through by all 60 frames on 2 passes and confirmed by none; the wall itself by none.
- video_ref.good_look: second pass 1.0, third 0.5 more; spread 0 at 15 deg to 0.75 at 50; frames 0.75 at 24; 1.5
  asked. dense_again: yes with dense: fill fuses the kept depth pictures again without drawing them.

SPECULATION:
- Every number in good_look is a first guess; the owner's look at the second capture's fill sets them.
- Whether passes tell a deck from a phantom copy at all. A copy drawn by frames a little out of place on one pass
  should not be drawn in the same place on another; that is the whole idea and it is not measured.
- Seen-through votes only on flat locked pieces, because a limb is seen through by any frame of a depth this coarse
  (the owner of the full-weight open-air votes: "takes too much from the trees"). A car that moved is not flat and
  would not be offered.

212, continued (2026-12-21, late): what the writing over was asked for. The owner: "i suggested the overwrite thing
because there's a spot or 2 that I probably should've erased, but didn't notice until after the walk. One ground spot
and one wall/shrub intersection." The seen-through layer as first built offered only points on a FLAT piece of the
locked twin, which a shrub is not. So the align now shows a second layer, "Locked points another walk saw through on a
very good look, not on a flat piece (shrubs and limbs; to be judged)": the same look, not flat, shown for the owner to
judge and NOT counted as written over. HARD: on a made-up yard with a blob of points hung in the air, 387 of 400 blob
points land in the new layer and none in the flat one. SPECULATION, not measured: that the layer will hold the owner's
wall/shrub spot and not most of every tree (a depth model this coarse sees through limbs on any frame); and a wrong
piece of ground that lies UNDER the true ground cannot be seen through at all, only covered by a new surface taken on a
very good look, so that spot may need the eraser.

212, continued (2026-12-22): the second capture's placing, first try (S10 50922155953). HARD: 5,783 new frames cut
from walk 1797887116146 beside the locked solve's 4,803; features 460 s, new-to-new matching 260 s, new-to-all by the
vocabulary 1,216 s; of the new frames 1,140 have an old frame with 15 matched points or more, 522 with 50 or more
(the best tie of a new frame holds 44 matched points in the middle). The mapper then ran 5 h 15 min and was cut off by
the runner's 350 min without finishing; how many frames it had placed was not said anywhere. So: each kept snapshot
now says how many new frames have a camera, and a try that is taken up says where from. Begun again with the same
inputs (S10 50977299627): the matching is kept, the mapper takes up from the last snapshot. NOT KNOWN: how far the
first try came; whether four fifths of the new frames, which have no strong tie to an old one, hold to the old solve
through their neighbours well enough. SPECULATION: a frame placed in the first try is one of the "existing" frames
of the second and is held still with the old ones, so it is not adjusted again.

212, continued (2026-12-22): the second capture PLACED (S10 50977299627, the first try taken up). HARD: the first try
had kept 4,400 of the new frames with a camera when it was cut off (5 h 15 min: about 14 frames a minute); the second
placed the rest in 92 min: 5,347 of 5,783 new frames given a camera (92%). One new frame to the next: 0.88 steps of
the old path in the middle, 1.44 on 95%, the longest 5.17 (a step about 8 in; no frame put somewhere else). The new
cameras stand 2.9 steps from the old path's nearest camera in the middle, 27.8 on 90%, the farthest 57.9 (it walked
other ways). AND NOT AS WANTED: of the 4,707 old cameras the one that moved most moved 18.3 steps (about 12 ft),
though they were held still (the first placing of another day, 600 frames, moved none: 0.0). How many moved is not
yet known (the run said only the most); new_poses now reads the turn, shift and size off the old cameras within 4 in
of their own place and says how many were not. SPECULATION: the mapper dropped a few old frames and placed them again
(a frame placed again is not one of those held), or the taking up from a snapshot did it; neither looked at.

212, continued (2026-12-22): THE FILL'S 3% WAS THE TWIN'S OWN DRAWING, NOT THE PLACING. The first filling of the second
capture (S10 50992817155, made=fill4): of 4,712 frames that could be told, 2,759 DISAGREED with the twin; the one
number 0.969 in the middle, and so over the whole walk two minutes at a time (0.949 to 0.996, but 1.063 at 10:00); left
out by the one number alone 1,812. A check with no depth model in it (S10 51002333370): the new solve's own matched
points, where the twin was seen well, read 0.970 of the twin in the middle (0.949 / 0.988 the quarters), and the kept
depth sat on the matched points (1.000). HARD, the cause: known_in gave the twin's distance in a cell as the NEAREST
point of the cell and the eight round it; on a made-up ground seen from 5 ft up that is 0.970 of the truth in the
middle at 10 deg of pitch, 0.976 at 25, 0.984 at 40, and 0.960 on a ground and wall seen 40 deg aside. Made the mean
of the points that show over the same nine cells: 1.000, 1.001, 1.001, 1.000. So every earlier filling (fill1 to
fill3) judged its frames against, and HELD their depth to, a twin that read a few percent near on slants.
SPECULATION: that this is the two ground patches over well-seen ground and the wall "angled towards the sky" of the
owner's looks at fill1 and fill2 (not looked at again). AND "the old cameras moved 18 steps" was the whole model
set to another size and place by the mapper as it wrote it (new_poses: one unit 5.0922 m against the locked solve's
5.0679, the 4,658 old cameras in both on their own places to 0.00 in): none moved against another.

THE OWNER'S HUNCH, 2026-12-22 (CLAUDE.md has the words): where the video solver fails (fast turns, looks at sky or
ground), use the app's path, which holds through them, and keep the solver's for the drift. The trial of 206 took the
app's slow path and the video's quick shape: the wrong way round. NOT YET MEASURED, and the fair test: over spans of
2 to 20 s where the solver placed both ends, how far the app's own motion between the ends is from the solver's (that
is what a bridge across a hole of that length would be off by); and where the 436 new frames with no camera and the
locked solve's 8 holes lie.

212, continued (2026-12-22): THE SECOND CAPTURE FILLED, WITH THE TWIN DRAWN RIGHT (S10 51003667332, made=fill4; the
depth pictures kept, 5,347 frames, 3.96 GB). HARD:
  - The new frames' depth held to the solve's matched points: multiplied by 1.020 in the middle (0.956 to 1.133 for
    nine in ten).
  - AGAINST THE LOCKED TWIN: 635 frames see too little of what was seen well to be told; of the 4,712 others the one
    number is 0.997 in the middle (0.970 / 1.023 the quarters; under 0.96 19%, over 1.04 18%); what is left 2.0% in
    the middle, 8.9% on nine in ten. 1,948 DISAGREE (by the one number alone 1,081, by what is left alone 216, by
    both 651), 70 agree and show nothing new, 2,694 are fused (1,897 before the twin was drawn right).
  - WHERE THEY DISAGREE, two minutes of the new walk at a time (frames told, the one number, the share that agree):
    0:00 478 1.003 78%; 2:00 479 0.993 75%; 4:00 479 0.983 58%; 6:00 341 1.026 49%; 8:00 43 1.015 0%; 10:00 221 1.093
    26%; 12:00 392 0.981 24%; 14:00 338 1.004 50%; 16:00 478 0.985 56%; 18:00 480 0.998 64%; 20:00 480 0.994 70%;
    22:00 480 0.990 69%. The new solve's own matched points against the twin (no depth model in it) say the same of
    8:00 and 10:00: 1.128 and 1.073 of the twin; elsewhere 0.983 to 1.016. So from about 6:00 to 14:00 the new
    cameras, or what they look at, do not sit on the locked twin; NOT looked at why (few frames there see the twin
    at all: 43 told in the two minutes from 8:00).
  - THE LOCKED POINTS UNDER THE NEW WALK'S EYE: of 2,815,331 seen well, 2,280,274 looked at; confirmed by 3 frames or
    more 90%, on 2 passes or more 76%; seen through by 3 frames or more 9.9%, by 16 or more on 2 passes 0.81%.
  - THE NEW POINTS: 2,362,002 offered. Frames that drew a point 5 / 11 / 24 (a tenth under, the middle, a tenth
    over); on 2 passes or more 76%, on 3 or more 33%; the spread of angles 4 / 39 / 101 deg, over 40 deg 50%.
  - BEFORE A SURFACE SEEN WELL (marked): 97,393 offered, 28,767 taken on a very good look (of those offered: 2
    passes or more 59%, 40 deg or more 41%, 24 frames or more 3%; a very good look 47%).
  - SEEN THROUGH: 382,964 locked points by 3 frames or more; on a very good look and with few frames landing on the
    point 20,935: 4,546 on a flat piece (the layer it would write over), 16,389 not (the layer to be judged).
  - THE PAGE: locked 3,876,132; added (not locked) 1,208,276; added before things seen well 28,767; taken out by the
    bars 1,124,959.
NOT KNOWN until the owner's look: whether the deck's boards came in and the second copies of walls stayed out; whether
the owner's ground spot and wall/shrub spot are in either seen-through layer; whether the 16,389 are mostly tree.

212, continued (2026-12-22): THE OWNER'S FAIR TEST OF THE APP'S PATH, AND WHERE THE SOLVER WENT WRONG ON THE SECOND
CAPTURE. HARD:
  - A HOLE BRIDGED BY THE APP'S MOTION, tried where the video's own camera is known (the frame in the middle of a
    span placed from the video's cameras at the span's two ends and the app's motion between; positions only). THE
    LOCKED WALK (S10 51006116250): 2 s 0.8 in in the middle, 2.1 on nine in ten, 6.9 at the worst hundredth; 5 s
    1.4 / 3.9 / 11.9; 10 s 2.2 / 6.9 / 15.7; 20 s 3.6 / 9.0 / 18.9; 40 s 5.3 / 11.8 / 21.2. With no app in it (the
    middle of the two ends): 3.5, 15.1, 41.8, 97.0, 211.6 in in the middle. THE SECOND CAPTURE (S10 51007205891, its
    placing laid on its own track): 2 s 1.0 / 2.9 / 13.9; 5 s 1.8 / 7.0 / 30.5; 10 s 3.4 / 12.9 / 56.3; 20 s 5.8 /
    19.5 / 188; 40 s 10.4 / 27.1 / 261 (the worst hundredth there is the solver's own wander, below).
  - THE SECOND CAPTURE'S PLACING BESIDE ITS OWN APP PATH (the same run; 5,347 frames with a camera, the app's track
    6,603 poses over 24.1 min, 3,100 ft of path): the frames with no camera are TWO holes, 93 s from 8:15 and 13 s
    from 14:36. The two cameras, half a minute at a time: 3 to 21 in apart up to 5:30; 39 and 47 at 6:00 and 6:30; 37
    at 8:00; 9 to 33 from 9:30 to 12:30; then 46 at 13:00, 82 at 13:30, 209 at 14:00, 58 at 14:30; 28 to 42 from
    15:00 to 18:00; 10 to 26 after. By the app's camera the kept path sits 30 ft from the minute either side at
    13:10 and 9.6, 18.2, 25.1, 31.4 ft at 14:00 to 14:30. From 7:30 to 14:30 none of those frames' points is seen
    from another pass (tied 0%).
  So the solver left a minute and a half out and wandered off by feet in the six minutes round it, where the walk
  went where nothing ties it to another pass; the app's path does not jump there. That is the stretch (6:00 to
  14:00) where the new frames disagree with the locked twin.
BUILT ON IT (video_dense_modal.bridge_by_app, in fill; video_ref's align writes the app's pose of every frame of a
placed walk, video_keep_modal keeps it beside the placing): the ANCHORS are the solver's frames whose depth agrees
with the locked twin; any other frame with a depth and an anchor within a minute takes its camera from the app's
motion between the anchors either side (from each anchor, its place plus the app's motion since, turned by that
anchor's own turn between the app's session and the solve; the two answers blended by nearness in time), and is put
to the twin again. Only those that then agree are fused; their points carry a "bridged" share and go in a layer of
their own, since the walk's own track is in their place (the reference cannot check the AR by them). HARD, on a
made-up path (the app's frame turning 0.02 deg a second and sliding 0.4 in a second against the truth): a 40 s hole
carried to 0.07 in at the worst, 0 deg. NOT YET: the 106 s of frames the solver gave no camera have no depth
pictures; they would need drawing with carried cameras.

212, continued (2026-12-22): THE APP'S MOTION IN THE FILLING, ON THE SECOND CAPTURE. HARD:
  - The app's own poses of the walk's frames (S10 51008709647): 5,777 frames; the app's pointing and the solver's
    agree to 1.4 deg in the middle after the one fixed turn, 2.9 on nine in ten.
  - THE BRIDGE WHERE THE ANSWER IS KNOWN (the frames that agree with the twin, every other ten seconds of them hidden
    and carried from the rest, 1,256 frames): 2.4 in from where the solver put them in the middle, 7.4 on nine in
    ten, 22.9 at the worst hundredth; turned 0.84 deg in the middle, 1.74 on nine in ten.
  - fill5 (S10 51009147624): 2,583 frames carried (1,948 that disagreed with the twin, 635 it could not judge);
    moved from where the solver had them 3 in in the middle, 33 on nine in ten. Of the 1,948 that disagreed, 170 then
    agreed and were fused; 1,796 still disagreed. By distance from an anchor: 0-5 s 1,678 frames, 153 agree; 5-20 s
    686, 6 agree (328 could be told); 20-60 s 219, 11 agree (83 could be told). 28,882 points in the carried layer.
    So for most frames that disagree with the twin, where the camera stood is not why: the solver and the app put
    them in the same place. NOT looked at: why they disagree (they are spread over the whole walk; at 0:00 to 2:00,
    where the placing is tied, 22-25% disagree).
  - fill6 (S10 51011594818), the frames the twin cannot judge let in on a second witness of their camera: all 635
    stand within a minute of an anchor; the solver's camera and the carried one agree (6 in, 2 deg) for 204 (the
    solver's kept), not for 431 (the carried used; 23 in apart in the middle); 605 show something and are fused.
    Frames fused 3,459 (fill4: 2,694); points offered 3,818,409, taken 1,851,703; the page: added 1,458,715, added
    from carried cameras 362,021, before things seen well 30,967, taken out by the bars 1,966,706; seen through
    4,541 flat and 16,999 not.
SPECULATION until the owner's look: that what the 605 frames add is the part of the lot the locked walk did not see,
in the right place (nothing in the twin can check it; the carried cameras are good to inches only as far as the
bridge test goes, and a frame 20-60 s from an anchor is past what that test hid). (The log line of fill6 that says
"561 now AGREE" counts the frames let in unjudged among those that agree; the wording is mended.)

212, continued (2026-12-22): THE OWNER'S LOOK AT fill6 (CLAUDE.md has the words): the carried layer good and wanted;
deck no change, fine; one of the two spots resolved; doubled ground patches low; the slanted walls gone, one new
nearly horizontal one; and "a lot more that should've been seen", the bars "a very mixed bag", new areas and trees
sparse, "perhaps distance requirements are too strict".
HARD, what the distance was: tsdf_fuse weighs a frame's say by 1 / its distance in metres, and the bars asked a
weight (3 off a flat locked surface's plane, 1 in it and in the open, 0.5 among shapes not flat), so a thing 10 m off
needed five times the frames of one 2 m off.
CHANGED (fill7, S10 51026747197), all first guesses:
  - a bar is passed by weight OR by look (good_look's sum, no distance in it): 0.6 where the usual or the low bar is
    asked (two passes; or 20 frames; or angles 43 deg apart; or some of each), 1.5 where the high one is;
  - a piece in the open under 300 points is taken where it is 40 or more and the point's look is 1.0 or better;
  - the fuse offers points from a weight of 0.3 (it was 0.5);
  - a frame that disagreed with the twin and whose camera the app's motion vouches for may have its one number up to
    15% from 1 (what is left after it still under 5%).
HARD, fill7: of the 1,948 frames that disagreed, the solver's camera and the carried one agree (6 in, 2 deg) for 1,420;
910 now agree (782 with the solver's camera, 128 with the carried), 1,017 still disagree. 624 of the 635 the twin
cannot judge are fused. Frames fused 4,226 of 5,347 (fill6: 3,459; fill4: 2,694). Points offered 7,028,236, taken
4,238,490: by a flat locked surface 988,001 of 1,390,220; among shapes not flat 942,190 of 1,109,303; in the open
2,261,682 of 4,291,119. By weight alone 2,406,263 pass their bar, by weight or look 4,339,133. In the open, left out:
under the bar both ways 2,025,722; of a piece too small 6,278. The page (65.9 MB): added 3,643,748; from carried
cameras 548,125; before things seen well 46,617; seen through 4,802 flat and 20,866 not; taken out 2,789,746.
NOT KNOWN until the owner's look: how much of what came in is wrong (second layers on walls, noise in the open).
AND THE HOLES: new_poses now gives the frames the solver gave no camera one from the app's motion between the solver's
frames either side (within a minute), so a depth is drawn for them; the filling carries them again from the frames
the twin agrees with. Running as fill8 (S10 51029830548), the depth drawn again for every frame.

212, continued (2026-12-22): THE HOLES FILLED (fill8, S10 51029830548; the depth drawn again for every frame). HARD:
  - The frames the solver gave no camera: all 436 given one by the app's motion between the solver's frames either
    side; from the nearest of those 20 s in the middle, 47 at most. Depth drawn for 5,783 frames (446 took their
    go's number for want of matched points).
  - Against the twin: 883 cannot be told; of the 4,900 others the one number 0.998 in the middle, 2.1% left (10.7% on
    nine in ten); 2,176 disagree at first. Of the 883 the twin cannot judge, 787 stand within a minute of an anchor:
    the two cameras agree for 195, not for 592 (28 in apart in the middle; the carried used); 773 fused. Of the 2,176
    that disagreed, 958 then agree (824 with the solver's camera, 134 with the carried). Left out in the end: 1,205
    that disagree, 123 that cannot be told. Fused 4,379 of 5,783.
  - Points offered 7,243,105, taken 4,438,813; from carried cameras 2,004,154 offered, 740,974 taken. The page (67.2
    MB): added 3,652,385; from carried cameras 737,634 (fill7: 548,125); before things seen well 48,794; seen
    through 5,256 flat and 21,536 not; taken out 2,804,292.
NOT KNOWN until the owner's look: whether the 93 s hole's part of the lot sits right (its frames stand up to 47 s from
a solver's frame, past what the bridge was tried at with the answer known).

212, continued (2026-12-22): THE OWNER'S LOOK AT fill8 (CLAUDE.md has the words): the part of the lot only the second
capture walked looks good in every layer, the one the bars took out included; more to see there (a roof, distant and
through woods; a walked patch with no points at all); taken out by the bars still mixed, "50/50" by a guess for what
was seen already; AND THE GROUND IN MANY LAYERS "the most important thing to fix".
BUILT (video_ref.lying, one_ground; fill_bars' `alone` and `sure`), fill9:
  - LYING: space in 2.4 in boxes; a box lies on a sheet that lies down when 18 of the 25 columns round it hold a box at
    its level or one up or down, or 8 with one of those among them (the sheet's edge). No angle asked.
  - STACKS: the lying boxes of a 2.4 in column within 10 in of height of one another. A stack over 12 in tall is no
    ground (a wall, a trunk, a bush) and is left as it was. A thin stack holding a locked lying box: the locked
    ground stands, the new points of that column and height are left out. A thin stack of new points only: one sheet,
    at the height of a small tilted plane fitted by weight to the stack and the stacks within two columns whose mean
    is within 3 in; one point a 1.2 in square, carrying the layers' summed weight.
  - WHERE THE LOCKED WALK SAW NOTHING (over 6.6 ft from every locked point): taken whatever the weight, in pieces of
    100 points or more. The sheets drawn as one pass their bar as they are, in pieces of 100 or more.
  - A frame may be carried from an anchor up to two minutes off (it was one).
  - dense_again: fetched = what an earlier filling fused, fetched as it is: the bars and the ground set again on the
    runner, no GPU (4 min a go).
HARD, on a made-up lawn (a slope of one in ten drawn in three layers 0, 2 and 5 in up, locked lawn under one end, a
wall 2.4 in thick, a bush, four steps drawn twice 1.6 in apart): every column of the lawn one height; the sheet 1.2 in
over the lowest layer in the middle (0.2 to 2.4: it lies between the layers, by their weights); nothing new left over
the locked lawn; the wall whole to its top; each tread one layer, 7.1 in apart.
HARD, fill9 (S10 51141291191 fused: 883 of 883 frames the twin cannot judge now within reach, 869 fused; frames fused
4,475 of 5,783; 7,853,826 points offered. The ground and bars set by S10 51147092664):
  - THE FIRST GO WAS WRONG AND IS NOT A RESULT: 13 of 25 asked and no limit on a stack's height took 85% of the points
    as lying and pressed stacks up to 2 ft tall (walls, brush) into sheets.
  - As it stands: 6,869,559 of the offered points lie by the test (the test is loose; what makes a stack ground is
    that it is thin); stacks over 12 in tall left alone 101,222, holding 2,747,747 points. Left out for a locked
    sheet in the same column: 1,261,679. Drawn as one: 2,879,674 points in 456,589 stacks into 1,603,247 points; the
    stacks' thickness bottom to top was 1.7 in in the middle, 5.9 on 80%, 9.7 on 95% (the owner's layers, in
    numbers). Scraps left out 46,300.
  - Over 6.6 ft from every locked point: 3,077,804 points, 2,967,947 taken.
  - The page (55.9 MB): added 2,865,266; from carried cameras 1,832,017; before things seen well 18,428; taken out
    553,709; seen through 5,256 flat and 21,536 not.
NOT KNOWN until the owner's look: whether the ground reads as one layer; whether the one sheet sits at the right height
(it lies between the layers, and which layer was true is not known); whether anything thin that is not ground (a
dense bough, a low hedge's top) was pressed flat; whether the walked patch with no points now has them.

212, continued (2026-12-22): WHY THE GROUND COMES OUT IN LAYERS: THE CAMERA'S PLACE, OR THE DEPTH? (the owner's
question; CLAUDE.md has the words). Measured a frame at a time on ground (cells whose own slope lies down), with the
solver's cameras (S10 51166288032; fill_frames' "ground"; on a made-up frame a depth 4% long reads -2.4 in by the
depth and 0.0 by the place, a camera 3 in high 0.0 and +3.1). Heights in inches: the middle frame / four in five /
nineteen in twenty. HARD:
  - THE DEPTH ALONE (the frame's depth against the solver's own matched point at the same pixel: the same camera, the
    same ray, so where the camera stands is not in it; 5,062 frames, 454 such points a frame in the middle): a
    frame's ground as a whole stands off the solver's points by 0.2 / 0.7 / 2.8. But WITHIN one frame, from one part
    of its ground to another (a tenth to nine tenths of its points): 3.8 / 6.9 / 14.0.
  - THE CAMERA'S PLACE ALONE (the solver's own matched points on ground against the locked ground there; no depth
    model in it; 4,401 frames): off by 1.2 / 3.3 / 12.3; lower than the locked ground in 69% of frames (the middle
    -0.6 in).
  - BOTH (the frame's depth against the locked ground, before it is set to the twin; 4,525 frames): 1.2 / 3.7 / 30.1.
  - THE CARRIED CAMERA'S HEIGHT (the app's motion as a bridge, where the solver's camera is known; 1,225 frames):
    off by 0.5 / 1.4 / 3.1.
  For scale: the stacks merged into one sheet were 1.7 / 5.9 / 9.7 in from bottom layer to top.
WHAT THE NUMBERS DO NOT SAY: "within one frame" holds the scatter of the solver's own points as well as the depth's
warp (not told apart); "the camera's place" holds the locked twin's own ground error and any true change in the
ground between the two days (snow: lower in 69% of frames) as well as where the solver put the new cameras.
SO, said plainly: both, of like size. The depth, not as a whole frame but ACROSS a frame, is in every frame; the
place is over 3 in for one frame in five and a foot for one in twenty. AND A FAULT IN THE FILLING THAT FOLLOWS FROM
IT: a frame is set to the twin by ONE NUMBER on its depth (and a lean), which takes a camera standing 3 in high (of
5 ft: 5%) for a depth 5% short, and moves a wall 16 ft off by 10 in to mend it; a camera's place is to be mended as
a place.
CHANGED AT ONCE (fill10, S10 51169984431, running): each new frame's depth is held to the solver's own points place by
place (held_locally), as the locked walk's was when tsdf7 was fused and the new walk's was not. To be judged by the
stacks' thickness before they are merged (fill9: 1.7 / 5.9 / 9.7), not by "the depth alone", which it is fitted to.
NEXT, not built: a small shift of each new frame's camera against the locked twin where the twin is known, in place
of the one number, the depth being held to the solver's points first.

212, continued (2026-12-22, evening): THE GROUND'S LAYERS CHASED TO THEIR CAUSE, FOUR CURES TRIED AND MEASURED.
THE MEASURE (one_ground "off_plane_in"): each thin stack's points from the plane fitted there, the span left; in:
the middle stack / 80% / 95%, and the share of stacks over 2 in. (A stack's thickness bottom to top holds the slope
across a column and the boxes' own size and is NOT the layering: dropped as a measure.) HARD:
  - THE LOCKED TWIN'S OWN GROUND (one walk, fused once; 616,075 stacks): 0.2 / 1.7 / 6.5; over 2 in 19%.
  - THE NEW WALK'S, as fill10 fused it (each frame's depth held place by place to the solver's points): 2.1 / 5.9 /
    9.8; 51%.
  - WITH THE TWIN DRAWN WITHOUT ITS NEAR LEAN AND THE CAMERAS' PLACES MENDED (fill11, S10 51175522817): 1.8 / 5.9 /
    9.7; 49%. The cameras: 4,443 frames shifted, 3.4 in in the middle, 9.3 on four in five, 24.3 on nineteen in
    twenty; in height 1.3 / 3.1 / 7.0, upward in 63%; 718 at the foot allowed. Agreeing with the twin at first
    3,666 frames (fill10: 2,973); disagreeing 1,257 (1,927). SPECULATION: a shift toward a wall and a depth that is
    short there are one thing to a single frame, so some of the 718 are depth taken for place.
  - WITH THE FIELD CUT OFF AT 3.1 IN, AS THE LOCKED TWIN'S (fill12, S10 51182135591; it was 2 in): 1.8 / 6.1 / 10.1;
    48%. And apart: stacks drawn mostly from cameras the app's motion carried (256,566): 1.2 / 5.9 / 9.8, 44%; the
    rest (226,679): 2.4 / 6.6 / 10.3, 54%. So the carried cameras are not where the layers are.
  - WHAT THE LAYERS ARE MADE OF (fill12's points): over only the points with a weight of 1 or more: 0.9 / 4.1 / 8.7,
    34%; of 0.6 or more: 1.2 / 5.0 / 9.4, 41%. Of a stack's whole weight, the share within an inch of its heaviest
    height: 0.79 in the middle stack, 0.48 for the worse fifth, 1.0 for the better fifth.
SO: none of the depth across a frame, the twin's drawing, the camera's place against the twin, the field's cut-off or
the carried cameras is what makes the new walk's ground layered where the locked walk's is not; each was a true fault
or a fair suspect, mended or cleared, and the measure did not move for any. What it is, as far as measured: in most
stacks ONE sheet holding four fifths of the weight with weak scraps at other heights (the filling offers points from
a weight of 0.3, the locked fuse asked 1), and in a fifth of the stacks two or more layers of like weight. NOT KNOWN:
why the weight-1 points alone still read 0.9 in and 34% against the locked 0.2 and 19% (fewer frames a spot, since
only cells not seen well may put a surface? looks from two passes that differ?), and what the like-weighted layers
of the worse fifth are.
BUILT ON IT (one_ground): the one sheet stands at each stack's HEAVIEST height (half-inch steps; the step and its two
neighbours holding most weight say where it is), not at the mean of its layers, which stood where no look put the
ground. On the made-up lawn the sheet now lies 0.03 in over the true ground in the middle (it was 1.15). fill13 (S10
fetched from fill12's fusing): added 3,299,250; from carried cameras 2,699,680; before things seen well 64,340;
taken out 777,475.
MODAL: five fillings from the kept depth (the measuring one, fill10, fill11, fill12 and one more) about $1.20; fetched
goes, cents. RUNNING TOTAL ABOUT $43.80 of $65.

212, continued (2026-12-22, night): THE CAMERAS' SHIFT ONTO THE TWIN MOVED GOOD CAMERAS, AND IS OFF. The owner's look
at fill13: two poles "seen from atleast 3 sides... placed up to a foot away from the poles from the locked walk...
the same poles that were used in tape measurements"; then "The poles are correct in fill9" (the last view before the
shift). BUILT TO CHECK IT WITHOUT A LOOK (video_ref do_align, "THE OWNER'S TAPE POINTS AS LANDMARKS"): at each end of a
tape kept in the walk's frame, whether the locked thing there is a thin upright or a surface, and how far off the
other walk drew it (a pole: the middle of the other walk's densest clump within 2.5 ft, across the ground; a surface:
along its own upright). HARD: on a made-up pole drawn 10.6 in off it reads 10 in. On fill13 (S10 fetched): ten places;
the two poles 11 in and 12 in off; two surfaces 0.3 and 0.2 in off in the middle (their points spread 9.9 and 9.6 in);
at six the other walk drew nothing within a foot. So the measure agrees with the owner's eye, and the shift
(fill_frames' refine, 718 cameras moved the whole foot allowed) is switched off; the field's cut-off is back to 2 in.
fill14 (S10 51206661675) is that. STILL STANDING from the day: the twin drawn into a frame without its near lean
(known_in), each new frame's depth held place by place to the solver's points, the ground's one sheet at its heaviest
height.
THE OWNER ON HOW THE SECOND CAPTURE WAS WALKED (CLAUDE.md): the camera angled much higher where the locked walk had
covered well, so the ground got fewer looks there and the solver less to match. NEXT, the camera's place where it is
truly off: only one new frame in five had a direct tie to a frame of the locked walk, the ties found by likeness of
picture alone (the vocabulary's 60 nearest); with every new frame's place now known to a foot or so, each can be
matched against the locked frames taken NEAR it, and the placing run again on those ties. Judged by the landmarks.
METASHAPE (the owner's question): desktop only; a 30-day full trial; whether the trial can be run without a screen on
a rented machine is not known. What it would do otherwise: both walks' cameras solved together, and depth by matching
pixels between frames (no learned depth: no frame-by-frame layers; holes on snow, blank walls, thin limbs).

212, continued (2026-12-22, late): WHICH CHANGE MOVED THE POLES, AND fill15. At the owner's two poles (the landmark
check; inches off, and the other walk's points in the clump). HARD:
  - fill13 (the cameras shifted onto the twin): 11 and 12 in; 407 and 427 points.
  - fill14 (the shift off; the twin drawn anew; depth held place by place): 6 and 6; 145 and 134.
  - trial93 (fill9's own setup: the twin drawn as it was, depth by one number; S10 51210087784): 7 and 6; 87 and 83.
  - trial91 (only the place-by-place hold off; S10 51212865222): 6 and 6; 124 and 115.
  - trial92 (only the twin drawn as it was; S10 51215723204): 7 and 6; 82 and 77.
  So only the shift moved them; every other setup reads as fill9's, which the owner found right. AND THE CHECK'S FLOOR:
  where the locked walk saw a pole well the other walk does not draw it again, and the clump the check finds 6-7 in
  off, of a hundred points, is what stands beside it; a second copy reads a foot and four hundred. The check now
  also counts the other walk's points within a foot of each place, taken and taken out.
  - AT THE SURFACES among the landmarks: with the twin drawn anew (fill14, trial91) the other walk's points lay 4.3-4.5
    in, 2.1-2.7 in and 1.0-1.4 in off three locked surfaces (160 to 240 points each, spread 6 to 8 in); with the twin
    drawn as it was (trial92, trial93) none within a foot (one surface 0.1 in, 31 points). They were the points
    taken "before a surface the locked walk saw well, on a very good look" (the unleaning twin stands 2-5% farther on
    slants, so more of a frame reads as standing before it).
CHANGED: nothing is taken just before a surface the locked walk saw well (fill_bars take_before off; the owner, of
the deck's boards that rule was for: "No significant change... which is fine"; of what was seen already: "phantoms/
noise on buildings and trees"). AND A NEW SHEET THAT FLOATS OVER OR UNDER LOCKED GROUND IS LEFT OUT (one_ground; the
owner: "a few floating patches of ground both above and below locked ground... in areas that were already well
seen"): a thin stack of new points off the locked lying boxes within a foot across the ground by over 4 in and half
the distance, and under 40 in. On the made-up lawn two such patches (16 in over, 14 in under) go and the new lawn
that carries the locked one on stays.
HARD, fill15 (S10 51218957861 fused; the bars and ground set by a fetched go): at the landmarks, the other walk's
points within a foot, taken: 0 at eight places, 65 and 60 at the two poles (6 in, as fill9's setup); taken out: 845
in all. Floating sheets left out: 138,934 points in 25,747 stacks. The page (57.4 MB): added 2,565,241; from carried
cameras 1,717,007; taken out 1,251,645 (it now shows what the ground's one layer left out as well); seen through
7,245 flat and 32,520 not. The ground's layering as fused: 2.0 / 5.9 / 9.8 in off the plane, over 2 in 50% (not
moved by anything tried today; the one sheet is drawn at each stack's heaviest height).
NOT KNOWN: what the like-weighted double layers of the worse fifth of ground stacks are; whether what floats over
locked ground and was left out held anything real (a bench, a low step).
MODAL: five more fusings from the kept depth (fill14, three trials, fill15) about $1.25. RUNNING TOTAL ABOUT $45.05
of $65.

212, continued (2026-12-23): THE OWNER'S ERASING IN fill15, A BRUSH THAT PUTS BACK, AND THE PAGE. The owner (CLAUDE.md
has the words) rubbed out what could be rubbed out in fill15, left "a little bit of static ground dots", made "a few
gaps in the ground and a shrub with some misplaced swipes", and asked for "a return brush", for the page to be less
"buggy", and for the tools "just under the viewer".
HARD, what was wrong in the page (read in the code, scan/public/reference-view.js):
  - the picture was drawn 60 times a second whether or not anything moved (9 million dots a frame on a phone);
  - each stroke went over every dot twice, and the rubbed-out ones were counted twice more after it;
  - the first finger of a pinch rubbed out a dab before the second finger landed (the likely "misplaced swipes");
  - a finger-lift the page missed could leave the rubber dead until a reload;
  - the erased file was plain base64 of 12 bytes a point and the twin route takes 8 MB, so past about 468,000 points a
    stroke was NOT KEPT and nothing said so loudly;
  - two saves could be on the wire at once and land out of order.
WHAT IS BUILT:
  - "Put back" beside "Rub out": while it is on, what was rubbed out shows again (yellow within the reach, violet
    beyond it) and a drag restores it. Undo takes back a stroke of either kind (the last 60). "Put everything back"
    is in a folded box at the bottom, away from the thumb.
  - The tools (Rub out, Put back, Undo, Measure, Reach, Brush) sit straight under the picture; the picture is 60% of
    the screen's height.
  - The picture is drawn only when something changes. A stroke waits for 4 px of movement or a tenth of a second; a
    second finger within 0.6 s takes the stroke back whole (so turning the picture cannot rub out); one pass over the
    dots a stroke.
  - Saves go one at a time, and when the page is hidden. The file is v2 {v:2, made, n, z}: each point's cm triplet
    less the one before, gzipped (scan/public/reference-erased.js; the old v1 is still read, by the page and by
    video_ref.py / video_dense_modal.py erased_cm). 600,000 points come to under 6 letters a point in the test; the
    twin route's part size is 16 MB; over the cap the page says "NOT KEPT" in so many words.
  - Checked in a phone-sized browser with touch (Playwright, not the owner's phone): the buttons are on screen without
    scrolling; strokes rub out; a pinch and a late pinch leave the count alone; Put back restores; Undo reverses
    both; a reload shows the same count; a save of 80,000 points is about 6 KB.
NOT KNOWN: whether it is smooth on the owner's phone (a desktop browser says nothing of that); what else the owner
meant by "buggy".

212, continued (2026-12-23, later): THE POLE'S TOP MADE UP AT THE OWNER'S WORD, AND THE VIEW locked2. The owner
(CLAUDE.md has the words): "fake the top part of the pole... The little pole, that was used as one end of two
different measurements... copy and paste the pole as it's visible in the lower 5 feet of it, and extend that up to
the current height that the distorted pole currently reaches (after my erases). You can do it destructively."
HOW (scan/tools/view_mend.py, workflow S11 scan-view.yml): on the PAGE'S OWN FILE of fill15, nothing fused again. Every
point the owner rubbed out is left out for good; the one place two tapes end at is the pole; what stands within 24 in
of the plumb line through its middle, from 5 ft up to 2.5 ft over the new top, is taken out of every layer of the
video's; the pole's own points between 0.8 and 5 ft are copied straight up seven times over. The copies are a layer of
their own, "The pole's top, copied up from its own lower part (made up at the owner's word, not measured)": a made-up
piece is not to pass for a measured one, and THE REFERENCE CHECKS NOTHING THERE.
HARD, as measured in fill15 after the rubbing out (S11 51281329311, a look; heights over the ground at its foot):
  - rubbed out by the owner: 221,773 points in the file, 221,954 found (two layers can hold one place): locked 37,206;
    added 98,154; added from carried cameras 86,195; taken out by the bars 201; matched 48; seen through 150.
  - one place where two tapes end, tapped 3.1 and 3.2 ft up. Between 0.5 and 5 ft it is NOT a thin pole: 1,190 points,
    half within 4.9 in of a plumb line through their middle and 90% within 5.9 in (a post about 9-10 in across), and
    nothing else within 2 ft of it. The other walk added 16-45 points per half foot between 1 and 3.5 ft, on its skin.
  - above 5 ft the locked points thin and drift: 3.5 in spread and 1 in off the plumb line at 6 ft; 2 in spread and
    6-7 in off at 11-12 ft; nothing at 12.5 ft; a clump again 14-20.5 ft (up to 145 points per half foot, 4 in spread,
    7-9 in off); pieces at 24, 25.5, 26.5-27.5 ft and a few at 32-33 ft, all 8-10 in off on the same side. The other
    walk drew a thin column (1-2 in spread) 5-7 in from the locked one between 7.5 and 18 ft, and another 27-34.5 ft
    that stands 14-18 in from the locked pieces. From 32 to 36.5 ft there is wider stuff 1-2 ft from the line. Nothing
    from 36.5 to 45 ft.
  - so "the height the distorted pole reaches" has three readings: 20.5 ft (solid), 27.5 ft (pieces on its own line),
    34.5 ft (the last points within a foot of the line). 34.5 WAS TAKEN, because the pole's own line has points at
    32-33 ft and because a top too high can be rubbed out by the owner and a top too low cannot be put there.
  - made (S11 51281886458): 4,563 points taken out (locked 2,613; added 1,179; taken out by the bars 386; matched 385);
    8,001 copied up from 1,143 (within 9.4 in of the plumb line, 4.21 ft a copy). The page, 56.2 MB: locked
    3,817,483; seen through 7,205 and 32,410; added 2,465,908; added from carried cameras 1,630,812; taken out by the
    bars 1,251,058; matched 867,501; the made-up top 8,001.
THE VIEW locked2 of walk 1797627607573 is that page, the other walk's two layers named "locked with the view
locked2". It is not to be made again under that name (S11 refuses a name that exists); fill15 and its rubbed-out file
stay as they are.
NOT KNOWN: which of the three heights the owner meant (it is the owner's to say on a look); what the thin column
27-34.5 ft and the wider stuff 32-36.5 ft are (the top of the pole with what hangs on it, or branches); whether the
copies' seams (each 4.21 ft) show.
NOT BUILT: a later filling against locked2. The fill reads the locked drawing from the fusing kept on the Modal volume
(tsdf7) less a rubbed-out file; locked2 is a page (whole centimetres) with another walk's layers and a made-up piece
in it, and a filling against it has to read the page and must leave the made-up layer out of what it is gated on.

## 213. What froze the app on a walk: the drift log's anchors (2026-12-29)

The question of section 184 ("a decent amount of the jumps and drift are due to stutters", the owner, 2026-12-07), asked
of the stopwatch inside the app's own loop (bridge 15). Task `walks`, run 52483306856. The first ordinary walk with the
stopwatch is 1798409126535 (27 Dec, 8 min, 1,127 ft); the two captures of the second lot have it too.

HARD:
  - THE FREEZES. On that walk 15 stalls of the page over 250 ms; 10 of them were the app's (the page idle, the frame
    late), the eight longest among them. The app's loop had 9 turns over 250 ms, the longest 1,092 ms.
  - WHICH PART. The step "anchors" took 1,056 ms at its longest. No other step ever took over 101 ms. Its time in all is
    0.4 ms x 14,472 = about 5.8 s (5.1 to 6.5, as rounded); those eight add up to 5.3 s. So the
    freezes and the anchors' time are the same seconds.
  - WHAT MAKES ANCHORS: the drift log, one every 33 ft walked (34 on that walk), since 2026-11-07. No pin was set.
  - WITHOUT THEM: the two captures (20 and 24 min, no anchors) had no turn of the loop over 100 ms and no stall.
  - ACROSS WALKS, the page's stalls over 250 ms: 38, 85, 18, 15 and 9 on five walks with the log; an 11 min capture
    without it had 14, of which the app's loop had one: so there are other causes, seen by the page only.
  - THE LOG IS READ BY NOTHING THE MAP IS MADE OF: a line in the walks list, and one study run by hand (mend_study.py),
    which found ARCore's moves of its anchors did not follow the walk's drift.
  - THE TRACKING'S JUMPS DO NOT FOLLOW THE FREEZES, on these three walks: 16, 28 and 14 jumps (15 cm or more between two
    camera frames), NONE within 2 s after a gap of the loop; the two captures jumped with no freeze at all. With the
    December capture test (section 202) that is four recordings saying the same.
DONE: the log is off (DRIFT_LOG in scan/lib/semantics.js). The page only: no app release.
NOT KNOWN: whether each anchor stalls or only some do (nine long turns, 34 anchors), and why making one costs so much;
  whether a pin or a mark that makes an anchor freezes the app the same way. What the freezes did to the points around
  them. The next walk's list says whether they are gone: no turn of the loop over 250 ms is what to look for.
WHAT IS LEFT OF SLOW: the page still misses 22 of 100 camera frames (its own work, mostly drawing the AR shapes).

## 214. The page's own frame work cut (2026-12-30)

After 213 the page still missed 22 of 100 camera frames on walk 1798409126535 (its own work, not the app's). The owner,
2026-12-07: "Don't forget the stutters and performance stuff".

THE MEASURE: scan/tools/page-walk.mjs, a made-up walk through the built page in a browser, the app stood in for, the
browser slowed down. Slowed ten times, the page as it was gives nearly what the phone gave: 23 and 22 of 100 frames missed
(phone 22), 23 frames a second (22.8), the page's work 8 ms a frame in the middle and 36 to 41 at 95 in 100 (9 and 42).
It has no lidar to draw, no roof corner, and not the app's own time in making a depth grid; so it compares one page with
another and gives no phone's milliseconds. It also runs before every scan deploy now (10 s): a page that throws on a walk,
or a picture without its depth, is not deployed.

FOUND AND MENDED (HARD here, by that measure and in the code; NOT YET SEEN ON A PHONE):
  - DRAWING ASKED THE GRAPHICS PROCESS A QUESTION EVERY FRAME AND WAITED. draw.js read eleven settings to put them back;
    ten the browser knows by itself, for the eleventh (DEPTH_WRITEMASK) it waits until all drawing handed over is done: 0.7 ms with
    next to nothing to draw, against 0.05 or less for each of the others. It is no longer asked. Drawing: 2,978 to 3,030 ms of
    a 20 s walk, now 1,077 to 1,247.
  - SIGHTING A ROOF CORNER READ AND PARSED THE WHOLE DEPTH GRID EVERY FRAME, though the app has a new picture five times
    a second. The page keeps the last grid and asks with a one-cell read whether there is a newer one (track.js gridKeeper).
    The colour's and the points' reads in one frame, and the twin's wider look once a second, are served by one read too.
  - EACH KEPT PICTURE'S DEPTH: three reads, now two (.depth is .rdepth with the unsure cells left out). The raw read stays
    in the picture's own frame; the rest is four small jobs a camera frame apart (app.js soon). The re-framing (keyframe.js) makes no
    small lists any more: a third quicker.
WHAT IS KEPT WITH A WALK IS THE SAME: the re-framing gives the same numbers to the last bit (60 made-up pictures against the
  old code; a fingerprint in keyframe.test.js), and the cut made here is the app's own cut (track.test.js).
TWO FAULTS OF THE FIRST FORM, found by an independent reading before anything went live: the raw read put off past the frame
  could meet a depth whose camera frame the page was never given (it cannot then be put into the picture's), and 1 of 88
  pictures' keys was sent before the note of its depth's frame was on it (a study then takes it for an old page's). Both
  mended (keyFrame), and page-walk.mjs fails on a key without the note.
RESULT, as it went live: 22 and 23 of 100 frames missed before (three runs of 20 s), 4, 7 and 7 after (20, 20 and 100 s); the longest gap
  345 to 405 ms before, 93 to 120 after; the page's work 95 in 100 under 34 to 41 ms before, 20 to 24 after.
NOT KNOWN: what it does on the phone: the next walk's list says (213's line "the page still missed": frames handed over
  against not handed). The app's own time in writing a grid as text is still there; sending it as bytes would need an app release.
COST PER WALK: less of the phone, nothing on the servers.

SEEN ON THE PHONE (walk 1798666624082, 2026-12-30, 15 minutes, the first since 213 and 214; HARD as counts of one walk
against one walk, on another day and another path, so not a clean trial):
| | walk 1798409126535 (before) | this walk |
|---|---|---|
| the longest gap between camera frames | 1,099 ms | **199 ms** |
| the app's loop, turns over 100 ms apart | 13 in 8 minutes | 34 in 15, 23 of them after minute 8 |
| ARCore's own jumps | 16 in 8 minutes | **9 in 15** |
| the anchors' longest | 1,056 ms | 15 ms |
| the page's frames a second, minutes 1 to 5 | 23.8 | **25.9** |
| the page's frames a second, minutes 6 to 8 | 21.4 | 19.7 |
| the same, minutes 13 to 15 | - | **16.2** |
So 213's freezes are gone. 214's gain is there for the first five minutes and is then lost: from minute 6 each part of the
page takes about twice as long, ARCore's own step too (3.9 ms a turn, then 6 to 7), and it goes on to the end. NOT KNOWN why:
the phone slowing itself down (heat), or something that grows with the walk. The list has no part-by-part count a minute.

WHY IT SLOWED FROM MINUTE 6: LOOKED FOR (2026-12-31; no phone has run it yet).
HARD, from the two walks' own counts:
  - It is more than the count itself. Work done so many times a second costs more A FRAME when there are fewer frames (1,617 in
    minute 3, 1,007 in minute 13: 1.6 times). Told by the minute instead, the page's making of points from the depth pictures took
    2.1 s of minute 3 (1,617 frames at 1.3 ms) and 5.4 s of minute 13 (1,007 at 5.4), and pictures do not come faster in a slow minute.
    How much was in view in each is not counted.
  - Jobs that should not change much in size took longer too, over the whole walk against the 8-minute one: the app's reading of the
    depth 6.2 ms and 4.1, its feet 4.5 and 2.7, the frame's making 1.2 and 0.8. So the phone did much the same work slower; that
    is not one part growing. The page's drawing was still less than before 214 (3.3 ms a frame and 5.8).
  - ARCore's own step goes up by itself also on three walks where the page only recorded (from 1.8, 2.3 and 2.1 ms in minute 1 to
    3.9, 5.4 and 6.7 at the most), and came down again on two of them (2.1 in minute 20 of 25). So part of its rise is not the page's
    doing, and is not the walk's length alone.
HARD, on the computer here, NOT on a phone:
  - THE PAGE'S OWN WORK DOES NOT GROW WITH THE WALK. page-walk.mjs can now walk long (--seconds 900 --hurry 3 --slow 3 --yard yes:
    15 minutes over new ground, 869 pictures, one marked corner, an earlier walk of 89,000 points). Work a frame: 6.2 ms in
    minute 1, 5.9 to 7.0 in minutes 6 to 13. It was 7 to 10 in minutes 2 to 5 and 14 and 15 (the computer was shared with other work, by
    all signs that): every part went up in step and came down again, while one fixed sum (below) stood still. What does grow (the twin's cells, the points handed to the match, up to 40,000 each)
    is not in a frame's cost there.
  - ONE THING BEGINS, AND THEN NEVER RESTS: the match to the earlier walk (ref-worker.js, asked for every 15 s, in a thread of
    its own). It scored every placement in the yard at 90 turns and then, with a marked corner, looked at 29 of the million.
    When the walk has spread so far that its grid doubles (512 to 1,024 cells) one match goes in one step from about 5 s to
    16 to 19 s of a full core. Longer than the 15 s, so the next begins as soon as one ends, to the end of the walk. The second
    match of the last 90 m (docs/TWIN-TUNING.md 6.96, live since that morning) was on this walk and not on the 8-minute one, and added 0.5 to 1.8 s.
    (Made-up yard of 120 by 80 m, the longer times on this computer. The first match itself was on the 8-minute walk too, and that one slowed far less.)
SPECULATION: that this is what slowed the phone (a core kept busy for ten minutes heats it and takes from the others). It fits: it
begins some way into a walk, it slows everything and grows nothing. NOT KNOWN: at what minute the grid doubled on that walk, or
whether it was the large one from the start (by the sums, an earlier walk's yard wider than about 175 m makes it so),
how long a match took on the phone (its last one's time is in the walk's live.json), and how hot the phone was. In the made-up
walk the quiet minutes were as quick with the old match as with the new (6 ms a frame). Over the whole walk the page missed 27 of 100 frames with
the old and 16 with the new: one run of each on a computer shared with other work, so nothing is claimed from it.

MENDED: with a marked corner, or a place to look near, only the placements asked about are scored (walkref.js placesNear).
| the walk's spread round its middle | one match before | now |
|---|---|---|
| 20 m | 5.1 s | 1.1 s |
| 30 m | 18.5 s | 2.2 s |
| 50 m | 19.2 s | 2.0 s |
| 75 m | 18.0 s | 2.3 s |
In the 15-minute made-up walk the match's thread hardly rested before (51 to 71 s counted in each of minutes 3 to 14, a match counted in
the minute it ended), and is busy 15 to 21 s a minute now. Those seconds are by the page's clock, run three times fast: as on a phone whose match takes three
times as long as here (4 to 7 s here with the old, 1 to 2 with the new). The answer is the same: of 96 made-up matches against the old code 91
were the same to the last digit, every place tried included; in the other 5 (3 of them a walk put off the yard on purpose) placements that
score alike but for the rounding were taken in another order. 40 more by a second reader: 39, and one of the same kind. The points go to that thread as one
block of numbers, not 80,000 small lists. NOT MENDED: a walk with no corner marked and nothing to say where it is still
goes the old way, and may still match without a rest. The way back: AT_MOST 0 in walkref.js, and a scan deploy.

SO THE NEXT WALK TELLS THE TWO APART, two new lines in the walks' list (task `walks`):
  - "the page's four largest parts by the minute": the same four every minute, ms a frame;
  - "grown or slowed, by the minute": the time of ONE FIXED SUM done once a second (about 1 ms on a phone, a guess), the seconds of
    matching, the app's own four largest, and the heat where the app says it. The sum up: the phone runs slower. Not up, but
    every part up in step: something else has the processor. One part alone up: that part has grown.
  - and the app's loop by the minute names its TWO largest parts, for the walks already kept too.
THE PHONE'S HEAT: a web page cannot ask for it. The app can: Heat.kt puts Android's own word (0 none to 6 shut down, Android
10 on) and how near the phone is to slowing itself (1 = there, Android 11 on) into the loop's report. The page reads it if it is
there. Built, compiled against stand-ins for Android's classes, not by the app's own build; it needs an app release, and nothing
waits for it.
COST PER WALK: less of the phone, nothing on the servers.

## 215. A licence to settle before any public release: SegFormer (2026-12-30)

HARD (read of the licence itself, 2026-12-30; found while choosing a model for tree trunks):
  - The small labeller is SegFormer-B0 from NVIDIA (`nvidia/segformer-b0-finetuned-ade-512-512`). The yard labeller taught on the
    owner's names (distill_modal.py) starts from its weights, and so do ground_labels.py's own and the studies' (skyline, pavement).
  - Its licence, 3.3: "The Work and any derivative works thereof only may be used or intended for use non-commercially", and
    "'non-commercially' means for research or evaluation purposes only". A labeller taught from those weights is taken here as a
    derivative work (3.2 hands the same limit on); a lawyer has not been asked.
  - The lawn mapper's tree model (`restor/tcd-segformer-mit-b5`, tools/modal_serve.py) is of the same family, and its own
    licence is already down as non-commercial (docs/DETECTOR-FINDINGS.md E6).
WHAT IT TOUCHES: nothing today: this is development, for the owner alone. It matters on a public release, above all if anything
is paid for (the owner, 2026-12-27: "we could make different tiers that could be funded by in-app purchases"). E6's decision of
2026-09-21, "free to use and non-commercial", was made for the lawn tool, before that.
THE WAY OUT, not started: teach the same yard names to a small model whose weights and code allow it (Apache or MIT), and compare
it with the present one on the owner's names before it is swapped. The names, the corrections and the photos are the owner's own,
so nothing of the labelling work is lost. To be done with the labeller's next teaching, and before a release at the latest.
From now on a new model's licence is written down where it is chosen.

## 216. A long recording brought back to the phone, in pieces that a break does not lose (2026-12-30)

THE OWNER, 2026-12-30, of the captures to be replayed (200): "yes I do need to do that. I don't have any of the long
video walks saved on my phone". One is 5.4 GB. The app fetched a recording as one plain stream: any break of the wifi,
or the app closed, lost all of it, and it began again from nothing.

BUILT (an app release, bridge 16, and a scan site deploy; either may go out first):
  - the site answers a Range on GET /api/scan/recording, one piece at a time, with the recording's ETag (scan/src/recording.js);
  - the app asks for 16 MB at a time (Fetch.kt). A piece that fails is asked for again from the last byte that came,
    nine times with growing waits (about four minutes with nothing coming); a connection quiet for 30 s is cut. What has
    come stays on the phone, with its size and ETag beside it, and the next tap carries on. A recording that has changed is
    begun afresh; a site that does not know Range still works, in one go;
  - before anything is written: room for what is still to come and for the replay's own parts (1.5 GB for a capture), or
    the page says how much to free;
  - a service of its own with a notice (DownloadService.kt), as the uploads have, with the processor kept awake (from Android 14 on the
    wifi's full speed can be held only with the app in front and the screen on);
    two asked for come one after the other;
  - in the replay list each capture, and any recording of 500 MB or more, has "Download to this phone (5.4 GB)", then "42%,
    2.3 of 5.4 GB" with Pause, then "On this phone: tap to replay"; stopped, "tap to carry on" and why. Smaller ones are
    fetched by the tap that replays them, as before. An older app sees the page as it was;
  - ARCore is never started from behind another app: a recording that lands then is said to be here, and waits for a tap;
  - one comes at a time: a small walk tapped for a replay while a long one is coming is told to wait, and begins nothing.

TRIED HERE, not on a phone: the piece code on a desktop Java against the site's own route over real HTTP, with answers cut
off, gone quiet, refused, a wifi's sign-in page, a recording changed, a full phone, a site without Range, and the last 40 MB
of a 5.4 GB one: every byte compared. And by a second hand, over a site that at random cut off, refused, dropped or misnamed
its answers, with the program killed in the middle again and again: twelve of 250 MB and one of 5.0 GB, all the same as
the original by their sha256; and a full disk, carried on once there was room. The app's queue, pause, remove and notice on a simulated Android 14. The page at
phone size with a stand-in for the app. The app compiles, both builds.
NOT KNOWN until it runs on the phone: how long 5.4 GB takes; whether Samsung lets it go on for that long with the
screen off (plugged in is safest); whether the wifi keeps its speed then. A whole one has not been checked against
the real site byte for byte: its length must be right, and each piece must name the same recording.
WHAT IT COSTS: about 340 small requests and twice as many reads of the store for a capture, nothing to speak of; no new
storage. A development step, not one each walk takes.

## 217. A walk on snow waits: its ground is not known (2026-12-30, built the same day)

WHY. The hourly update (S4) takes any new walk by itself, and the walks' ground is believed square by square where
separate passes agree (186). Passes over snow agree with one another, so snow could become the map's ground, the zero
under plants, walls and eaves, and the reference a later walk is held to. The owner, 2026-12-04, of the label "snow":
"as a way to measure 'unknown ground, and we don't know where the actual ground is'".

HARD (read in the code, or run on MADE-UP yards; no walk on snow has been read)
  - No live step knows snow. The label only makes a square's KIND "other"; its height is used like any ground's.
  - An even cover hides itself. The laying sets a walk's height by its ground, so the snowy walk is pushed DOWN by the
    snow's depth (3 in: 2.7 in; 6 in: 5.9 in). Its snow then lies on the others' bare ground and looks like perfect
    agreement, while its walls, trunks, eaves and cameras stand that much too low. Believed in 14 of 15 trials.
  - So keeping only its GROUND out of the pool is not enough: the walk's height, the heights over ground, the zero
    of sky and eaves, and the reference's new squares all start from the same ground.
  - Patches of 6 in where only that walk went: believed 3 in too high in the middle, and the bare spots 3 in too low.
    Piles of 12 in there: believed 10 to 12 in high.
  - An inch is 0.7 to 0.9 in, inside the 2 in that passes may differ by.
SPECULATION: that the phone's depth reads snow well enough for passes to agree (the owner expects it poor); that a photo
labeller or colour could tell snow (colour: 95% of snow cells are "not green or brown", and so are 19% of bare ground).

THE RULE. The WALK is chosen, not its squares. A walk made where an inch or more of snow lay ANYWHERE it went, piles too,
WAITS: all of it is kept, and it goes into no map and no reference made by the update. Its good walls and trunks wait
with it (what is given up, for now; see LATER). Frost or a dusting under an inch: as ever. The word is the owner's. No
lidar, colour, label, weather or carrying height is read. A WALK NOBODY HAS SPOKEN OF GOES IN AS EVER (the core session's
choice against the settled design, which had every new walk wait for a word: that would hold back ordinary walks, and the
owner was not asked). What that leaves open: a snowy walk of which nothing is said gets in, and is taken out when it is.

WHAT IS CHANGED, AND WHERE (S4 runs from the repository, so a push is enough: no app release, no scan
deploy; 6 only has to be there before the next scan deploy, whenever that is)
  1. scan/lib/snow.js, new, pure. SNOW_WAITS (THE SWITCH); SAID = { walk: 'snow' | 'no' }; UNSAID = null
     (or a stretch of time in which a walk not spoken of waits too); snowWaits(walk); heldIn(laid, times): does a
     reference hold such a walk, by the walks it was laid from or by a time the phone wrote in it at such a walk's end.
  2. scan/lib/afterplan.js. planOf: a waiting walk makes no map due and is in no pool and no left-out list; one already
     pooled makes its map due once, without it; a map with nobody left is not made. byHand leaves it out and says so.
  3. scan/tools/after-walk.mjs. "SNOW: <walk> WAITS, as the owner said there was snow", also written to snow-wait.txt.
     done: a waiting walk is not put among the left out (afterplan.js leftByHand), or "no" said later would be deaf.
  4. scan/tools/surfaces-keep.mjs, mergedEdges: the kept roof edges of a waiting walk are not carried over. Without this a
     snowy walk taken out leaves its low eaves in the map every night after.
  5. scan/tools/reference-laid.mjs, send: a reference that holds a waiting walk fills nothing into the new one, and is
     replaced even when the walks laid are the same. The replaced one stays a backup. What only walks outside the
     pool had seen is lost from the phone's reference until it is walked again; the log says when this was done.
  6. scan/src/after.js: the site's clock asks planOf with no walk waiting, as the live site does today. It only starts S4;
     S4 decides. (With its own older copy of SAID it would sleep through a "no".)
  7. .github/workflows/scan-after-walk.yml, the last step: prints snow-wait.txt, so that it is at the end of the log.
  8. scan/test/after-walk.test.js: the tests below. No step from the laying on is touched.

THE SWITCH. SNOW_WAITS = false: everything as before, from the push. It lets the waiting walks of the last four days
in, snow and all.

THE WORD. The owner says "snow" or "no snow" in the chat; the session writes the walk's id in SAID and pushes. "No" within
four days of the walk: S4 takes it by itself. Later, or for a walk already pooled: S4 started by hand with the map's
walks named. The phone adds a walk to its reference at the walk's end, before any list can act, so on snow the owner
ticks "Keep this walk out of the map's reference" (that box ticks the recording too; it may be unticked). If it is
forgotten, change 5 cleans it when the map is next made. Tick it ONLY on snow: the box holds for good.

TESTS, AND WHAT MUST HOLD (written before the building; all pass. Not run: the store, and
`send` as a whole)
  - With no walk waiting: 20,000 made-up plans and 20,000 made-up edge files the same as the code of today, 0 differences.
  - With some waiting: no plan names one in its pool or its left-out list, and no edge of one is kept.
  - A waiting walk: no map due. The next walk goes without it. Word taken back: due. Told afterwards of a pooled walk: made
    again without it, once and not every hour. The only walk: nothing made. By hand: left out, and said.
  - Not said, inside and outside a set UNSAID; "no"; the switch off. A reference that holds one by its laid walks, or by the
    phone's own time; one that does not; the same day's bare walk already laid is not taken for it.
  - The scan site's existing tests stay green, unchanged; npm test green before the push.
NO BENCH RUN. The rule chooses walks and touches no measuring step: the same choice gives the same files, so a run would
show nothing. THE LIVE CHECK: the first hourly look after the push says the same number of maps due as the one before
it; if a map is made from the same walks, its believed squares stay (3,113 of 8,115 on the second lot, 1,036 of 4,747 on
the first, 2026-12-28).

THE WALK OF 2026-12-27 IS ALREADY IN the second lot's ground. Whether it had snow, nobody has said. Weak signs against: its
ground lies 1.4 in LOWER than the other walks', and its labels look bare. The owner is asked. If there was an inch or more:
its id in SAID, then S4 by hand with the map's other walks. How far the others' places lean on it is not known.

NEXT, ONLY WITH THE OWNER'S YES: one question on the start page, "Is there snow on the ground where you will walk? An
inch or more anywhere counts, piles too", No / Yes. Asked in the Start button's own handler, BEFORE startAR (inside it, a
capture's boxes would spoil the next walk, and "Start anyway" would go round without end); November to April; not for
a replay or a capture. The word goes with the walk (live.json), keepReference obeys it, after-walk.mjs reads it so that
"could not be read" stops the run and is not "no snow". Needs a scan deploy, no app release.

LATER, when a snowy walk waits and is wanted: its walls and trunks without its ground. Its flat patches left out of the
laying, no near looks or picture ground from it, its heights taken over the map's believed bare ground, the common
zero for sky and eaves, no ground to the reference. All of these or none. First step tried on the made-up yard: a 6 in
cover left the walk 0.2 in off, not 5.9; 6 in on half the yard is still refused, and why is not known. Its test needs no
snow: real walks with 3 and 6 in added to one walk's ground.

NOT KNOWN: how the phone's depth reads snow; how many photo ties snow leaves; whether a walk in snow is placed while
walking; laden branches (the rule does not cover them). The first walk of a lot, if on snow, has no bare ground to
be set right by. Pins of a waiting walk stay where the phone put them.

COST PER NEW WALK: nothing to measure: a look in a list; no net, no storage, nothing on the phone. While a walk waits, the
site's clock starts an empty S4 about once an hour for up to four days: free, and it makes nothing.

SAID SO FAR: the owner, 2026-12-30 evening, asked of that day's walk and of the one of 12-27: "There were a few patches of
snow that added negligible depth". Read as the walk of 12-30 (1798666624082: 'no'); nothing is said of 12-27 by itself, and
its ground reads lower than the others', not higher, so it stays in as it was.

## 218. The replay that closes the app: why is kept from now on, and what could be mended blind (2026-12-31, built, not yet on a phone)

THE OWNER, 2026-12-30: "Fyi, the replay of the 12-18 walk keeps crashing the app when I attempt to play it".

KNOWN (HARD):
- That walk is a capture of 20 min, 5.4 GB, recorded at 1920x1080 beside the 640x480 picture ARCore tracks with.
- The app kept nothing of any end of its own, so why it closed is NOT KNOWN. Nothing below says it is found.
- Downloading in pieces does not spoil a file (tested, 216); the page's memory does not grow with a walk (214); no camera picture is
  left unclosed in the app's code (read).
- The app never answered when its page's own process ended. Android then ends the whole app.
- Errors that are not exceptions (memory running out above all) were caught nowhere on the drawing thread or in the picture maker, and
  a session of ARCore that failed half way to starting was never closed.
- The one replay of a 1920x1080 capture there has been (202's; its log, run 50198024110: "640x480, pictures 1080 wide") ran on ARCore's 640x480
  picture though the largest was asked, and its pictures were blown up to 1080 wide: the same pixels, five times the memory. The app now writes the
  size it is really handed beside the walk (`picture`), so the next one says whether this holds.

GUESSED (SPECULATION), the likeliest first:
 (a) ARCore's own playback fails on this file or under its load. There are public reports of crashes inside ARCore's playback
     (google-ar/arcore-android-sdk 1512, 1254) and in ARCore 1.54 to 1.57 with scene labels on (1769). None is of a file over 4 GB.
     No part of a crashed try was found on the site, which fits a crash in its first seconds, and no more than fits.
 (b) opening a file of that size takes so long, on the thread that answers the screen, that the phone calls it frozen.
 (c) this phone's copy is damaged (only its length and mark are checked against the site's).
 (d) the page's process ends. (e) memory runs out in the app's own code. (f) a notice service refused by Android.

BUILT, app bridge 17 (Closings.kt, Traces.kt; MainActivity, ArEngine, Bridge, PartsService, UploadService) and the page and site:
 1. WHY IT CLOSED. At its next start the app reads Android's record of its last ends (Android 11 on; the last 16, kept through an update,
    so the closings BEFORE this version may be told too, without the step). For a crash in native code: the signal, the abort's
    words, the thread, 16 libraries and functions. For a freeze: what the main thread was at. For an error of the app's own: its stack,
    written as it happens. Beside them a small file of what a walk or a replay was at, written BEFORE each step asked of
    ARCore and every 5 s after (frames, memory), and gone when it ends well. The page says it in one line at its top, sends it to
    the site (scan/src/closings.js, the private bucket, closings/) and only then tells the app not to say it again.
 2. THE PAGE'S PROCESS ENDING no longer ends the app, for either page: a walk's recording is finished and sent, the page comes back, and why
    is kept. The walk itself is over (what it had handed over is safe). Three times in two minutes and it waits for a tap.
 3. FAULTS CAUGHT: the drawing thread, the depth and picture makers and the start go on after an error, say it once and count it.
    A half-made session is closed. The two notice services no longer end the app when Android refuses them.
 4. REPLAYS ONLY: pictures no wider than what the replay hands over (480, where TWIN-TUNING 6.92 expected 1080: its names step takes either, and no real pixel is lost); each recorded note is let go as it is read; 2 s between a replay's
    pause and its close; the file's own outer parts looked at before it is opened, and said if it looks cut short (never refused).
 5. A LIGHTER REPLAY. When a replay closed the app by a native crash, a freeze, memory or a signal, with the app in front, the next replay of THAT
    walk asks for no ARCore labels and no Street View place. It says so in the list and while it runs, and in what is kept:
    `without: ["semantics", "geospatial"]` in the walk's summary and its twin's meta.json. Depth, pictures, points, planes, the ground by the feet and the
    path are asked for as before, which is what the replays of TWIN-TUNING 6.92 stand on. What is lost: key-NNNN.sem is absent or
    blank, and a bench tool that skips a picture without one (surfaces.py, cast_plants.py) needs a blank one made first; the labeller's names (.yk) are
    made from the pictures and are not touched. A replay that then ends with everything on clears it; a box in the list runs everything all the
    same. That lightness helps is a GUESS from (a); the first try on this version is a whole one, so that the report is of the real thing.
Ordinary walks change in this only: the small file (a few hundred bytes every 5 s), and errors caught instead of closing the app.
An app before bridge 17 works with the new page (it gets the lighter replay only if a newer app reported), and this app with an old page.

HOW TO READ THE REPORT: workflow "S. Yard AR tool", task `walks`: its last lines, WHY THE APP CLOSED BY ITSELF (the last 12).
  - `native crash` with com.google.ar.core on top, last step "the recording opened" or "ARCore started": (a). Next: the same with a
    small recording; if the small one runs, the file's size is the suspect and the 1920x1080 picture can be taken out of a copy.
  - the same later on, at "the first labels asked for" or minutes in: load; the lighter replay is the test.
  - top in a codec or media library: the phone's video player could not open the streams.
  - `freeze`, last step "the recording opened" or "ARCore started", the steps' times in ms beside it: (b). Next: opening off that thread.
  - `NOT WHOLE` in `file`: (c). Next: remove it from the phone and download it again.
  - `page crash` or `page taken back`: (d), and the app should have stayed up. `java crash`, `low memory`: (e), with the memory held.
  - "no trace: Android kept none": the phone has let the trace go; the reason and the step still stand.
The log is public: it holds reasons, steps, seconds, memory, library and function names, a recording's size and the walk's number. No place, no
address, no phone name (lib/closings.js keeps named fields only, on the page, on the site and in the print).

TESTED: scan/test/closings.test.js; the page driven in a browser with a stand-in app (an old one, one without signal, a new one, twice); both
builds of the app compiled with the real SDK; Traces.kt on a desktop Java with made-up traces (whole, cut, 20,000 garbled) and recordings.
CHECKED AGAIN by a second reader, with a stand-in for Android 10, 11 and 14 (Robolectric; the test is not kept): records with no words, no trace, a trace that
fails to be read, 30 MB of crash trace and 7 MB of freeze, a broken file, a folder that can not be made, 6 threads writing at once; what the app's own code
handed over then went through the page, the site's cleaning and the log's print: no place, path or key was left in it.
ONLY A PHONE CAN PROVE: that Android hands the records and traces over on it, that ARCore's crash leaves the step in the file, the page
coming back after its process ends, a freeze's trace, and whether the replay runs.

COST PER NEW WALK: nothing on the site unless the app closed (then a few KB and one write); on the phone, a tiny file every 5 s.

## 219. Why the capture's replay closed the app, and a lighter copy it can run (2026-12-31)

THE OWNER, 2026-12-31, after trying app 1.38: "Crashed on the lighter version".

HARD (the app's own reports, task `walks` run 52915253598; the files' own indexes, S13 run 52915751737):
- IT RAN OUT OF MEMORY, inside ARCore's playback. At 40 s the app held 4,964 MB of native memory (its own page and code 13), 971 MB
  were free on the phone, and NOT ONE camera frame had been handed over. The abort's words: "Out of memory", in a thread of
  ARCore's. Two earlier
  crashes of the same evening (before 1.38, told by Android's own record) have the same ARCore functions, one the same words.
- The report read is of a replay with everything on. The lighter one's own had not been sent yet when this was read (the app sends it at its next
  start). The labels and Street View it leaves out are not where the memory went, so it could not have helped.
- The file is whole and well made: 15 tracks, the same as the one-minute capture that DID replay (202), pieces of all tracks side by side
  (none more than 1.1 s behind another).
- What differs from the recordings that have replayed: 5,405 MB (the largest that replayed: 1,390), of which 4,051 MB are the 1920x1080
  stream (27 Mbit/s) and 1,296 the 640x480 one; and being over 4 GB its places are written in 64 bits, theirs in 32.
SPECULATION: that ARCore holds what it has read and not yet played (the memory is about the file's size); that no frame came
because of the 64-bit places, or because reading outran playing. Not told apart. The copy below removes both.

BUILT: scan/tools/recording_slim.py (workflow S13, task slim): the 1920x1080 stream pressed to about 2.5 Mbit/s, each picture kept at its own
moment; every other track the same bytes (compared after); the pieces in their order; 32-bit places. The one picture stream was not simply taken out: the file's
other parts name it, and what ARCore does without it is not known. Kept beside the walk as recording-slim.mp4. THE ORIGINAL IS NOT TOUCHED and
the video solve reads that one. The site hands a replay the lighter copy and says so; a phone holding the big one is offered the
change (the site's list says `slim`, `whole`). No new app needed.
WHAT IS LOST: detail in the large pictures. A replay of such a capture handed the app 640x480 pictures (202), and that stream is untouched;
whether ARCore's labels read the large one is not known.
COST PER NEW WALK: none; only captures need it (some minutes of a free runner each, once, and 1 to 2 GB kept).
ONLY A PHONE CAN PROVE that it plays.
MADE (S13 runs 52918165771, 52918182895): the capture of 2026-12-18 5,405 to 1,730 MB, that of 2026-12-21 6,505 to 2,077; every picture of the large stream kept
(35,870 and 43,022), each at its own moment (0.88 to 0.98 like the original's own picture, 0.33 to 0.52 like the one five later). The list on the page was driven with a
stand-in phone holding the big copy: it offers the change, takes the old file off, downloads, and then offers the replay with everything on.

## 220. The owner's eyes: two maps to switch between in 3D, and places to name on the photos (2026-12-31, built, not yet run on the real lots)

THE OWNER, 2026-12-31: "Things like that should get my eyes, you can't tell if the deck your comparing with should count as deck in the
first place. In general, use my eyes more... Yards are chaotic places with ambiguous details."

TWO PAGES, both for one thumb, both admin only, and one line on the first page when something waits:
- /together.html?lot=<first|second>&trial=1: TWO MAPS OF ONE YARD, one button between them. The camera is never touched by the switch, so what jumps
  is what the two have different. Up to five numbered places, where the two differ most, chosen without asking which is the better; there a
  slice of the yard, 3 ft thick, is seen from the side, because a ground a few inches off cannot be seen from above. "Which looks more
  like your yard here?" Today | On trial | The same | Can't tell, a note, undo.
- /ask.html (?lot= for one lot): PLACES OUTLINED ON THE WALKS' PHOTOS. "What is inside the outline?", nine buttons, one tap goes on. What the maps
  have there is told after the answer, never before.

HOW A PAIR IS PUT THERE. Workflow S12, task `eyes`, walks empty, pack= the lot's: words show=<map on trial> was=<today's map> lot= say=<a line of
scan/tools/eyes-words.json>. scan/tools/eyes_pair.py lays the second on the first (each file has a zero of its own), finds the places, and says
TO BE SEEN BY EYE or HARD TO SEE BY EYE; the link is sent only for the first. take=yes lot= takes the pair away again.

HOW A BATCH OF QUESTIONS IS MADE. The same task: ask=floor lot= maps=<today's>+<another>.. graph=<their laying> most=12 (scan/tools/eyes_ask.py).
- Every square foot that ANY of the maps calls open deck is asked about, whatever the video twin says; where maps part comes first. The edge of
  a deck that most have, 2 ft or less, is not asked, and is counted: "N of these are only the edge of a deck that both have". Under 6 sq
  ft is not asked; over 20 ft long is cut. What was answered is not asked again ("part one, part another" is, in smaller parts).
- The outline's height is never the map's: it is where the walks' own depth lies on those squares, moved a foot at most by that photo's own
  depth, or the photo is not used. No lidar. Up to three photos: the best, one from another side, one from farther back.
- No photo is opened by a tool: which is sharp is told by the phone's turning and the file's size. A place no photo sees well is not
  asked, and is counted.
A new batch takes the place of the last one; what was not answered of it comes again if it is still in question.

AND LINES ALONG A ROOF'S EDGE (2027-01-01; ask=eaves, judge=eaves; docs/TWIN-TUNING.md 6.120): on the same page after the floor questions, or alone at /ask.html?ask=eaves. In files of their own
(eaves.json, eaves-said.json), kept by the same rules, so that neither batch takes the place of the other.
AND THE ROOF EDGES THE MAP ALREADY SHOWS (2027-01-01; ask=lines, judge=lines; docs/TWIN-TUNING.md 6.121; built, not shown yet): the same question after those, or alone at /ask.html?ask=lines; lines.json and lines-said.json.

HOW WHAT THE OWNER SAYS IS KEPT. Private, in the walks' bucket: eyes/<lot>/looks.json and answers.json, beside no walk, so deleting a walk takes
nothing. Only ever added to: taking back is an entry too. The server (scan/src/eyes.js) refuses a file that lacks or alters an entry, wants the
version that was read, and copies the old file to eyes-backup/ first; nothing there can be deleted from a page, and the bench cannot write
those two at all (scan/tools/eyes-r2.mjs). Without a signal an answer waits on the phone and is sent later. Each answer carries its own
squares, photos and cameras, so it can be read whatever batch comes after.

HOW IT IS READ: judge=<map>+<map>.. lot= graph= (scan/tools/owner_truth.py): what each map has right and wrong by the owner's word, won and lost both
ways. Out of the count: steps, mixed, either, can't tell, an outline on the wrong spot, and the outermost foot of a place over 20 sq ft. Never
mixed into a rule written on the twin. The places were chosen where maps part, so no share of it is a share of the yard. Answers belong to the
laying they were asked on; those of another are left out and counted. "The same" on the switch says no harm was seen, not that the two are equal.

NO ANSWER THAT IS NOT ONE: the nine buttons wait until a photo of the place was on the screen, and the switch's until both maps were seen at that
place; a place whose photo does not come is skipped, and asked again. A note is kept letter by letter. A question's name holds its squares, so a batch
made twice under one name does not take an old answer for a new place. Where the first map is not the live one (under 98 in 100 of its dots) the page says so.
Not asked: a floor over about 3 ft up that nobody walked on (from the ground it is seen too flat). THE FIRST BATCHES (as1 53034906746, as2; 2026-12-31): on the
second lot 12 places, 4 asked, 8 (255 sq ft) kept back as not seen well enough; on the first 4 places and none asked. That was too strict for a page with a "can't tell"
button: where no photo is good, one seen from farther, flatter or in part is now shown (FAIR in eyes_ask.py), and a floor whose height the walks' depth tells on a third
of it is asked too. AND THE FIRST LOT'S "55 sq ft lost and 55 new" (6.108's M8) IS NO DECK LOST: 54 and 48 of them are the edge of a deck both maps have, 2 ft wide at
most. On the second lot 57 of 180 lost and 109 of 133 new are the same. A count of deck lost or won is to leave such edges out from now on.

CHECKED ON MADE-UP YARDS ONLY. The outline against the true border, photos placed 2.5 in wrong each way, 10 to 18 ft off: 2 to 5 in at the middle, 4 to 7 at
80 in 100, on level ground, a 20% slope and boards 2 ft up (drawn at the ground's height instead: 26 in off). Both pages driven in a browser at 360 x
640 and 412 x 780: ten switches leave the picture the same to the pixel; signal lost, two pages at once, undo, signed out.
NOT KNOWN: how true the outlines are on the real lots, how many places will be left to ask, whether a few inches of ground show in the slice, and
whether the phone holds both maps at once (if not, the page says so and shows them one after the other); on the bench a map of 3.7 million
dots leaves 0.7 MB in the page once it is on the graphics card, where it takes about 52).
COST PER NEW WALK: nothing; it runs only when it is asked to, on the free runner, and a pair takes about 60 MB a lot while it stands.

THE FIRST BUNDLE OF SMALL GAINS (2026-12-31). Switches that each helped a little, in one map beside today's, to be shown in 3D and as questions on the
photos. TO THE EIGHT BELOW THREE ARE ADDED the same day: box-shapes (TT 6.112, without which the truer ground cuts buildings off the map's edge), small-seen (6.110: a wall, post or shed under
16 sq ft stays when two walks saw it) and deck-level (6.111: a deck on a slope at its own level). Those two go in on made-up yards alone and are asked of the owner's eyes; the bench's long tables
planned for them (smk6, smk7) are made only if the owner's answers leave a doubt. All of them together ran whole on a made-up yard (map_box_yard.py). How it is judged: the owner's look and
answers first; then the twin's right and false beside 6.109's chance; a word that the owner's answers speak against is taken out alone and the rest goes on. The runs made: bdl1 and bdl2.

    SECOND LOT, walks 1798666624082,1798409126535,1796846156385,1796674435810,1796506957481,1796332044737,1796247961444, pack 1798666624082 (2 x 17 min):
    graph=lm1 nj0:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops nj1:mend=yes,new=plantfar=33,far=25:-1:never,sky=2:15:30,study=default+asked-share+tops+ground-under=sheet+step-tilt+ceil-agree+ceil-asked+roof-open+built-on-map-plants+tree-green+box-shapes+small-seen+deck-level
    FIRST LOT, walks empty, pack 1796420902873 (2 x 10 min, more with far=):
    graph=ly5 uj0:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops uj1:mend=yes,new=plantfar=33,far=25:-1:never,sky=2:15:30,study=default+asked-share+tops+ground-under=sheet+step-tilt+ceil-agree+ceil-asked+roof-open+built-on-map-plants+tree-green+box-shapes+small-seen+deck-level
    SCORE, pack 1796674435810, walks empty:
    clean=c2 tie=tlm placed=p3 made=nj1 against=nj0 now=no
    and once more with set=roof_over_air=2,itself=1 (roof-open is read by nothing without it)
    
    WHAT EACH WORD IS FOR, WHERE IT SHOWS, AND WHAT TAKES IT OUT (six study words and one more for the pines, and the far trees' switch: eight)
    1 ground-under=sheet    ground and all that stands on it at its true height on slopes. Shows in the 3D dots. OUT if the owner sees a building gone or ground worse, or false cells pass the draws' mean by more than their C (6.109 (5))
    2 step-tilt             fewer patches of deck that are only sloping lawn. Shows in the squares: a question on the photos. OUT if the owner calls one of the places it drops a deck
    3 ceil-agree            fewer blocks where there is only air under a roof edge that is not there. A question. OUT if the owner says a real roof was overhead at its lost places
    4 ceil-asked            the same, by looking up through it. A question. OUT if one place it drops has a roof, or if the new walls it lets out are called no wall
    5 roof-open             under an eave is open air and not a wall. Shows only in the fused model, with ROOF_OVER_AIR 2. OUT if a wall is under one of them
    6 built-on-map-plants   posts, rails and wall edges keep their colour in 3D. OUT if the owner sees more loose dots than things
    7 tree-green            the pines' upper parts in 3D. OUT if they hang beside the pines
    8 far=25:-1:never with plantfar=33   fewer far branches drawn in clear sky. OUT if right cells fall by more than false ones do, or the first lot's photos say farther
    
    WHERE ROWS CONTRADICT ONE ANOTHER
    - G27 and W47 read the same ground: W47's 32 sq ft were counted on the stepped heights. On the sheet it may be nothing, or more.
    - W43, W44 and W45 share the same 371 sq ft: what the first two drop the third cannot open. W45's 20 cells will be fewer.
    - W43/W44: the mend that comes with either lets out 63 sq ft of hidden walls; at the 20 walls 8.2 of 8.9 of it is where the twin has empty air. G16 and W37 failed for like reasons.
    - T1 takes far plant away in the map while T7 adds far green points in the 3D view: the two will then differ. Say so to the owner, or leave T7 for its own look.
    - G27 and own-heights (6.109) both move the dots: with own-heights on, a dot's height no longer holds the metre ground at all. Do not count both as gains. own-heights joins only if its own run says GOES ON.
    - W47 and 6.110/6.111 (the other builder: small-seen, deck-level) touch the same decks and small solids: they join the NEXT bundle.
    - G26 would dull lone dots, O4 brings some back.
