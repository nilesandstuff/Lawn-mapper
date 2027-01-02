#!/usr/bin/env bash
# THE FOUR MEASURES ON THE REAL WALKS (core session, 2026-12-23; docs/TWIN-TUNING.md 5b, M4-M8): fetches what each needs,
# runs it and keeps its answer. Run by S12 (scan-tune.yml) from a checkout's root; PACK, RUN, WALKS and the Cloudflare
# token in the environment. Private files stay on the machine or go to study/twin-tune/; the log is each tool's own.
#   tune-measure.sh ground clean=<run> tie=<run> placed=<run> made=<map name> [learn=pack|mend|drop] [level=yes] [sure=1.5] [rule=<run>]
#   tune-measure.sh shapes clean=<run> tie=<run> placed=<run> made=<map name> [evidence=<score run>] [only=solids+plants+..] [airrules=yes]
#   tune-measure.sh lidar  clean=<run> tie=<run> [photo=yes] [lockbox=yes]
#   tune-measure.sh graph  [<knob>=<value> ...] [anyway=yes] [grids=no] [ties=<photos run>]      all walks laid on one another (walk_graph.py's knobs)
#   tune-measure.sh lot    graph=<run> [try=yes]
#   tune-measure.sh photos [<knob>=<value> ...] [placed=<run>]     the walks tied by their own photos (photo_ties.py), judged by the twin when placed= is given
#   tune-measure.sh refs  [graph=<run>]    the map's reference made from the walks where they lie, each walk left out in turn (reference-laid.mjs try), kept as a graph
#   tune-measure.sh saves made=<map name>    which save the walks are tied to, and what lies past its line
#   tune-measure.sh sky   graph=<run> evidence=<score run> [<knob>=<v> ...]    where the photos see through to the sky (sky_open.py), judged by the twin
#   tune-measure.sh skycells high=<skyframes run> evidence=<score run> tie=<run> [<knob>=<v> ...]    the same in the twin's own video frames (tune_sky_modal.py cells), kept as skyhigh-<run>.tar
#   tune-measure.sh gap   made=<map>[+<map>..] sky=<skyframes run> tie=<run> evidence=<score run> [clean=<run>] [graph=<run>] [lockbox=yes] [selftest=yes] [<knob>=<v> ...]
#                         how much light each made map (now: what the maps are given today) lets through its bare trees, against how much sky the twin's own frames show (tune_gap.py), each map beside the
#                         first; as=<new>:<map>:<name>=<v>,.. (the name in small letters) a map once more with the fusing's numbers changed; base=<name> the one they are set beside; without sky= judged by the walks' own photos (a lot with no twin); dense=yes instead: how much light the walks' own bare plant stops (tune_gap.py dense), by the frames and (graph=) by the walks' photos, or without sky= by the photos alone;
#                         lay=<new>:<way>[,<knob>=<v>..] the lidar's returns laid another way (tune-lay.mjs), the lidar alone; thin=<new>:<map>[,<knob>=<v>..] the plant solved for from the walks' photos (tune_thin.py; wants photos= or graph=);
#                         (still=1 among thin='s knobs: as the map's update solves, leaf=1 with it)
#                         carry=<new>:<thin's name> that solved light made into the words of a map's record (plants-solved.mjs), put into a copy of the record it was solved from, fused by fuse.js: one more map, and one line on how near it comes to the solved light itself (what goes live is what was judged);
#                         cross=<map>[,<knob>=<v>..] the same with each walk left out in turn; base=<name>+<name> all of it beside each of those;
#                         with graph= the walks' own photos too, for the densities to be fitted on. The skyframes run must be of 2026-12-24 or later (its sky block by block)
#   tune-measure.sh eaves made=<map> graph=<run> [clean=<run> tie=<run>] [evidence=<score run>] [lockbox=yes] [selftest=yes] [<knob>=<v> ...]    how much roof edge stands against the sky in the walks' photos, over the walls the walks hold themselves, each foot once and by what the walks' own labels call the wall (only a building's is roof edge), and one level line
#                         a wall judged by a walk left out, the twin's gutters (clean=, tie=) and the lidar's roof by its planes on the same pixels (eaves.py); reads only, kept as eaves-<run>.json (private: it says where the walls are). The map must be of 2026-12-24 or later (its seen-tops)
#   tune-measure.sh edges made=<map> graph=<run> [true-only=yes] [stands=<walk>] [apart=<walk>] [lens=bend|longer] [lot=first] [clean=<run> tie=<run>] [evidence=<score run>] [lockbox=yes] [selftest=no]    a building's roof edge found from the walls the
#                         walks hold, whatever stands behind it: a line many photos agree on, with something else than that wall past it (edges.py; the rule, frozen: docs/TWIN-TUNING.md 6.82; no number of it is a word). Same inputs as eaves. true-only=yes is step A: do the photos lie truer on a wall
#                         once each is trued on it? No edge is looked for, printed or kept, and stands= is refused; it also says which lens= step B is to have. lot=first reads rule 2 by the bars of the lot whose walks lie looser, and says that no twin is there to judge; without it step B wants clean= AND evidence=, for a lot is not to pass by a forgotten word. Told besides, from the same askings: the walk stands= (or apart=) names alone,
#                         and the others without it. Kept as edges-<run>.json (private: it says where the edges are). Its own 165 minutes, then NOT TOLD. Its self-test runs first, always (about a minute), for nothing else runs it; selftest=no leaves it out
#                         look=yes (step B alone, 2026-12-28): told besides, and nothing it tells is changed: at which step the edge of each foot that could be told is lost, and what was found and not found DRAWN on each walk's own photos (edges_look.py): twins/<walk>/edgelook-lines.json, private, beside the photos; the site reads it as that walk's part edgelook-lines.json
#   tune-measure.sh edges marks=yes made=<map> graph=<run> clean=<run> [tie=<run>] stands=<walk> [again=yes] [mend=again]    (mend=again, 6.117: its depth put back in its pictures anew from what the phone sent, by tune_lag.py as it is now; not kept.) CAN ONE WALK'S OWN PHOTOS HOLD ITS FILLED DEPTH TO ITS WALLS (wall_marks.py; the rule, frozen: docs/TWIN-TUNING.md 6.116)? A print; PACK must be one that holds that walk. Its self-test first. Kept as wall-marks-<run>.json (private; numbers alone)
#   tune-measure.sh edges marks=yes could=yes made=<map> graph=<run> clean=<run> [tie=<run>] stands=<walk>      STEP 0 OF 6.118, no model: how much of its filled wall depth a learned depth from windows of 4 photos could be asked of, and what that could buy of the haze count; the depth as 6.117 repaired it, put back anew without asking (mend=again adds nothing): the newest walk's by the mender as it was in run wm4, whose numbers must come out again, the older walks' by today's. Kept as wall-could-<run>.json (private; counts alone)
#   tune-measure.sh edges marks=yes could=<run>+<run>[+..]      those runs' walks put together by their wall dots, nothing read anew: the last line of 6.118 (4)'s table
#   tune-measure.sh edges marks=yes learnt=yes step0=<run of could=yes> made=<map> graph=<run> clean=<run> [tie=<run>] stands=1798666624082      THE ONE TRIAL OF 6.118 (5), (6): a taught net sees four of the walk's photos at a time with their cameras (learnt_depth.py), and the judge says the word (wall_marks.py --learnt).
#                         No map reads it. In this order: the cut of the network tried; the self-tests; the net's weights, by their sum, from the private bucket or else from their makers' page and then kept there; G0 on made-up yards (NO: nothing of the walk is fetched); the photos; the depth put back anew by today's mender (6.117);
#                         the net WITH THE NETWORK CUT and no key in its surroundings; the judge, the twin last. That walk alone, and ONE WORD: kept, it refuses another run; a VOID may be run once more. step0= says whose middles are read. Kept, private: learnt-<run>.tar (the depth, by photo), learnt-judge-<run>.json (counts), and the same as learnt-word-<walk>.json
#                         or learnt-void-<walk>.json. That the net has run is kept too (learnt-ran-<walk>.json): if the judge then comes to no word, the net is not run again, and learnt=<that run> in the place of learnt=yes, all else the same, asks the judge alone of the depth that run kept (no weights, no G0, no net). Some 50 minutes, reckoned from 2.4 to 3.8 s a window; 13,000 s for the net at the most, so that it all ends within the job's 340 min
#   tune-measure.sh edges marks=yes why=lt1 made=<map> graph=<run> stands=1798666624082      WHY K2 FAILED (docs/TWIN-TUNING.md 6.119 (2), wall_why.py): the signed gaps of K2's own pairs, by the depth that run kept. No net, no twin, no K again. made=, graph= and the pack must be that run's own. One word, kept as learnt-why-<walk>.json;
#                         a first VOID is kept as learnt-whyvoid-<walk>.json and may be run once more; yards of (4) missed are kept as learnt-whymissed-<walk>.json, and missed again by a tool mended since are the word NOT TOLD
#   tune-measure.sh edges marks=yes five=net step0=<the six runs of could=yes, by +> made=<map> graph=<run> clean=<run> [tie=<run>] [again=yes]      THE FIVE OLDER WALKS, THEIR NETS (6.119 (6)): only after why=, and not if that said THE NET. The cut, the self-tests, the weights and G0 once; then walk by walk the net (--five: near photos alone bear a cell out),
#                         its depth kept at once (learnt-<run>-<walk>.tar, five-ran-<walk>.json), and whether it is in order (wall_five.py order): no K, no twin. Those kept are passed over, so the same words sent again go on where a job's time ended. again=yes: a walk that was VOID, once what was wrong is mended, is run its one more time
#   tune-measure.sh edges marks=yes five=judge, all else the same      THE FIVE JUDGED TOGETHER, ONE PRINT (wall_five.py judge): only when all five nets have run. Kept as five-judge-<run>.json, and its word as five-word.json: that refuses any other. What five=net was asked with must be the same
#   tune-measure.sh edges held=twin made=<map> graph=<run> clean=<run> [tie=<run>] [stands=<walk>] [selftest=no]    WHERE THE HELD WALLS STAND, no photo read (held_twin.py; the rule, frozen: docs/TWIN-TUNING.md 6.89 (9) step 1; no number of it is a word): the lines the walks hold against the clean twin's walls, how far out,
#                         apart for lines held by ARCore's planes, by the map's squares, by both. The second lot alone: the first has no twin. Kept as held-twin-<run>.json (private; counts and inches). Its self-test first, one to two minutes. A few minutes in all. VOID ends red. At least one of the walks named has to be the lot's with the twin
#   tune-measure.sh shapes why=walls made=<map with study word tops> graph=<run> clean=<run> [tie=<run>] evidence=<score run> [was=<the kept map of the same words>] [stands=<walk>] [selftest=no]    WHERE A HELD WALL COMES FROM, AND WHETHER THE WALKS' OWN DEPTH KNOWS ITS FACE BETTER (walls_why.py; the rule,
#                         frozen: docs/TWIN-TUNING.md 6.90; no number of it is a word): which way of surfaces.py made each false square foot past the twin's walls, and the depth's face foot by foot, read by rows 1 to 5. A print: nothing is moved, and no map reads it. was= holds the map against the kept one square for square (another map is VOID).
#                         On the lot with no twin: shapes why=walls lot=first made=<map> graph=<run> (row 5 alone, at its held lines). Kept as walls-why-<run>.json (private: the faces, foot by foot). VOID ends red. Its self-test runs first, under a minute
#   tune-measure.sh shapes why=walls together=<the six walks' run>+<the five's>+<the first lot's>    the one word of the rule from the three: VOID unless all three were made by the same code of the tools and both of the second lot's with was=. (Launched ONE AFTER ANOTHER: of runs of one task GitHub keeps one waiting, and a third takes the waiting one's place)
#   tune-measure.sh shapes why=split made=<map> [beside=<the older map>] graph=<run> clean=<run> [tie=<run>] evidence=<score run> [othertie=<run> otherevidence=<score run>] [stands=<walk>] [looks=no] [thick=yes] [lockbox=yes] [selftest=no]    WHAT MADE THE FALSE SOLID PAST THE TWIN'S WALLS, AND WHAT MADE IT GROW (walls_split.py;
#                         docs/TWIN-TUNING.md 6.100; no number of it is a word): by step of surfaces.py with the ceilings told apart, by what the measure counted it for, by whose cells, by the looks that went through and those that stopped, by the walks' days; and of beside='s map to made='s, what is new, gone and changed hands, under ONE tie and ONE evidence.
#                         othertie= with its evidence: the same maps by another tie, the measure's own part. looks=no reads no photo and wants no graph= (a minute). A map made without the word tops is read too: its ceilings and its totals, no more. A print: nothing is moved, and no map reads it. Kept as walls-split-<run>.json (private: the squares). Its self-test first, seconds; selftest=whole besides holds surfaces.py's own dump and the files' road, some three minutes; selftest=no leaves it out
#                         thick=yes (6.101, with the looks): told besides, whose ceilings are seen through, each asked at its own height, and the print of walls drawn too thick, on the first half of the walls: its word is GO, BETWEEN, STOP or CLOSED. Of a map made with ceil-agree or ceil-asked, beside= the same map without, the pass rules of 6.101 are told by themselves
#                         (looks=no does for that); lockbox=yes opens the lock box for them, ONCE, after the rest has passed
#                         Of a map made with roof-open (6.102): beside the total as it was always counted, what is left with the roofs over open air not counted as wall, and whether they all lie on ceilings
#   tune-measure.sh dots  made=<map>[+<map>..] clean=<run> tie=<run> [hang=yes]    the 3D view's dots against the clean twin (tune_dots.py; docs/TWIN-TUNING.md 6.71). hang=yes instead: how many of them hang in air both captures saw empty, how many of those the other looks speak against, what of the map they make, and whether
#                         turning down what nobody else saw would show clearer shapes (the rule, frozen: docs/TWIN-TUNING.md 6.103; no number of it is a word)
#                         surface=yes instead: ONE SURFACE OF THE WALKS (the map made with the study word surface): its patches, and the seeds they began from, against today's bold dots by the rules T0 to T6 of docs/TWIN-TUNING.md 6.105 (frozen there), and what follows by them. One map a run
#                         sheet=yes made=<as live>+<the bundle>[+<told alone>..] [clean=<run> tie=<run>] [leave=<walk>[+<walk>..]] instead: THE GROUND DRAWN AS ONE SURFACE (ground-sheet.mjs, ground_sheet_judge.py; the rule, frozen: docs/TWIN-TUNING.md 6.122; no number of it is a word): how much of it the surface
#                         reaches, its bumps and a walk left out, by the dot files alone; then by the twin. The order of made= says what each map stands for. With no clean= (the first lot, which has no twin) step 0 alone, and its last line speaks for that lot only. leave=: walks taken out before anything is counted. A print: nothing is kept, no map reads it. Its self-tests first, under a minute
#                         why=level beside sheet=yes (ground_sheet_level.py; the rule and what follows from each answer, frozen: docs/TWIN-TUNING.md 6.128): after all that, WHY the floor stands higher or lower as one surface (D4 of 6.122): D4 in its steps, the faint dots' say, whose middle is the wrong one by the twin's shape,
#                         and the surface the dots drawn whole make alone asked the same bars. A print, in no word of 6.122; some two minutes more a map. Without a twin, what the dots alone say
#                         even=yes made=<without the word>+<with it> [clean=<run> tie=<run>] instead: two maps made alike but for the study word ground-even (ground_even.py; the rule, frozen: docs/TWIN-TUNING.md 6.129): are the ground dots doubted as readily for lying under as over, is no other dot
#                         touched, and, by the twin, are those drawn whole as near the ground as before. A file holding the walk kept unread is refused. A print, nothing kept, two minutes
#                         heights=both beside any of these: the judge asked twice of the same maps, its heights taken off where they belong and as until 2027-01-02, line beside line, and last the lines whose words are others (heights_beside.py; the rule, frozen: docs/TWIN-TUNING.md 6.126). heights=old: the old way alone. Both leave when the old rulings have been told again
#   tune-measure.sh trunks graph=<run> clean=<run> [tie=<run>] [taps=<walk>] [selftest=no]    does the phone's raw depth hold a tree trunk at all? Asked where one is KNOWN to stand (trunk_probe.py; the rule, frozen: docs/TWIN-TUNING.md 6.83; no number of it is a word): the clean twin's uprights,
#                         on the lot's walks where that graph has them, and the trunks the owner tapped on the walk taps= names, in its own frame (fetched as the phone sent it, its old grids put right by tune_lag.py and kept: lag-<walk>.npz, mend-<walk>.tar). Nothing is searched for, no lidar is read. Kept as trunkprobe-<run>.json (private: places)
#                         blind=yes: 6.83's step 2 (trunk_blind.py): trunks looked for in each walk by itself, nobody saying where, and each find asked of every other walk. No taps= with it; the twin is told beside, in no rule. Kept as trunkblind-<run>.json, and each walk's
#                         finds drawn on its own photos as twins/<walk>/edgelook-trunks.json (both private; the site's edges.html shows them)
#                         blind=yes why=yes (2026-12-28), and with it alone taps=<walk> beside blind=: after the word, which stays what it is, at which step of that look each upright KNOWN to stand is lost, the same for all the squares searched, what each step left out would find,
#                         and what the photos' depth and names hold there (trunk_why.py; in no rule). Kept as trunkwhy-<run>.json (counts only). Its own self-test runs too, about a minute more
#   tune-measure.sh trunks graph=<run> stripes=yes [clean=<run> [tie=<run>] | lot=first] [taps=<walk>] [selftest=no]    TRUNKS BY THE PHOTOS ALONE (trunk_stripes.py, 2026-12-28; the rule, frozen: docs/TWIN-TUNING.md 6.86; no number of it is a word): a trunk is an upright stripe, its bearings from
#                         many photos meet at one spot, and each find is asked of a walk that had no part in finding it. No depth is needed. clean= (or taps=) lets it say whether the KNOWN uprights are shown at all, in no rule; lot=first is for the lot with no twin. Kept as trunkstripes-<run>.json, and the finds drawn on each walk's own photos as
#                         twins/<walk>/edgelook-trunks.json (both private; it takes the place of a drawing by blind=yes). Its self-test runs first, on made-up woods, some 30 minutes of one core; selftest=no leaves it out, and is not to be used to get past a condition of 6.86 (6) that does not hold
#   tune-measure.sh trunks graph=<run> outline=yes [clean=<run> [tie=<run>] taps=<walk> | lot=first gate=<the other lot's kept run>] [upto=gate] [selftest=no]    UPRIGHTS BY A TAUGHT OUTLINE (trunk_find.py, 2026-12-30; the rule, frozen: docs/TWIN-TUNING.md 6.98; no number of it is a word). ONE LOT a run: what
#                         a taught net paints as a stem in each photo gives a few outlines, their bearings from many photos meet at one spot, and each find is asked of a walk that had no part in finding it. Gate two comes first (are the KNOWN uprights shown: the owner's taps, the twin's), and its STOP ends the run; upto=gate: paint and gate alone, no
#                         finder; clean= and taps= go together, for the gate can only stop when both fail; gate=: the lot with no known uprights is told what that run's gate said (a run of other code: VOID), and without it upto=gate is wanted. Kept, all private: trunkoutline-<run>.json, each walk's paint-<walk>.npz (painted once: the next run takes it from there), the finds drawn as twins/<walk>/edgelook-trunks.json (in the place of a drawing by blind= or stripes=).
#                         THE NET (trunk_weights.py) is NVIDIA's to the root, research only: BENCH ONLY, it never leaves this machine but for the private bucket. Its self-test runs first, made-up woods, some 30 minutes of one core (four here); selftest=no leaves it out, and is not to be used to get past a condition of 6.98 (6) that does not hold
#   tune-measure.sh trunks outline=both runs=<a>,<b>    the one word of 6.98 (5), of both lots' kept runs together (seconds; the two of one code, or VOID). Kept as trunkoutline-both-<run>.json. It never says what a find IS: that is for the eye, and the owner is asked first
#   tune-measure.sh trunks told=<a kept run of outline=yes> graph=<its graph> clean=<run> seeds=<the run that kept the cloud and the trunks> tie=<run> placed=<run> [selftest=no]    WHAT THAT RUN'S FINDS ARE, BY THE TWIN (trunk_twin.py; the rule, frozen: docs/TWIN-TUNING.md 6.98 (13); no number of it is a word): does the
#                         cloud made of the videos have a trunk at each? The second lot only. A print: it changes no word of that run. No net, no photo, no lidar. Minutes. Kept, private, as trunktold-<run>.json. Its self-test runs first, about a minute
#   tune-measure.sh trunks cure=count graph=<the laying's run> new=<the new walk> [selftest=no]    THE ONE CURE AFTER BETWEEN, steps 1 to 3 (trunk_cure.py; the rule, frozen: docs/TWIN-TUNING.md 6.98 (14); no number of it is a word): was the laying of the five and the new walk good enough (VOID), the five alone find afresh and their finds are KEPT, then the COUNT
#                         alone: how many of them 16 of the new walk's photos hold, crossing, by where the photos were taken; of that walk names and no picture leave the pack. Under 8: NOT TOLD, no share. walks stays empty; pack= is the walk the pack with ALL SIX walks' photos is kept under. One count a walk. Kept, private: trunkcure-<new>-finds.json, trunkcure-<new>-count.json. Its self-test runs first, two minutes
#                         BEFORE IT, the laying: task lay, walks <the five>,<new>, words keepback=2 (3 where a VOID says that too few of the new walk's ties were kept back), and NOT start=live: the live maps are laid with the walk kept for the proof
#   tune-measure.sh trunks cure=ask graph=<the same> new=<the same> [selftest=no]    step 4: the new walk painted, and the word GO, STOP or BETWEEN on it alone. Refused unless the count kept says 8 places or more, of these very finds. Kept as trunkcure-<new>-word.json and its paint-<walk>.npz. A VOID of either is kept as trunkcure-<new>-void-<run>.json and holds up nothing
#   tune-measure.sh undersides made=<map> graph=<run> [clean=<run> tie=<run>] [lot=first] [stands=<walk>] [selftest=no]    A ROOF'S EDGE FROM THE PHONE'S OWN DEPTH, SEEN FROM BELOW: where an eave's underside, gutter or fascia ends in the depth picture, joined over a walk's photos into lines (eave_edges.py; the rule, frozen: docs/TWIN-TUNING.md
#                         6.84; no number of it is a word). It looks for edges first and has no gate. A walk's depth is its mend-<walk>.tar (or a new app's own grids); a walk without is VOID and named. The second lot wants clean=; lot=first has the first lot's bars for the place and no twin. stands=: the word is that walk's alone, where the reference put it, and the
#                         others only bear it out. Kept as undersides-<run>.json (private: the lines, and by photo what is to be drawn on it). Its self-test runs first, some 3 minutes; selftest=no leaves it out.
#                         At the end what it kept is DRAWN on each walk's own photos (eave_look.py): twins/<walk>/edgelook-undersides.json, private, beside the photos; the page /edges.html shows it. With stands= that walk's alone is put: the others are the lot's own run's to draw. A drawing that fails ends the run red and loses nothing: the kept file is put first
#   tune-measure.sh undersides draw=<run>    that alone, for a run already kept, a minute: its file fetched, drawn and put beside the photos of every walk in it, or of those named in walks alone (for a run of stands=<walk>: name that walk, or the lot's own drawing of the others is written over); nothing is searched, judged or kept anew
#   tune-measure.sh undersides carry=yes made=.. graph=.. [the words above]    WHOLE ROOF EDGES (eave_carry.py; the rule, frozen: docs/TWIN-TUNING.md 6.85): the same search once more, and its lines carried on by where the building's NAME ends in photos that need no distance there (A); and edges over held walls by names alone, two walks each by itself (B).
#                         Kept as eave-carry-<run>.json (private), drawn as twins/<walk>/edgelook-carry.json beside 6.84's own drawing, which stays. Its self-test first, some 9 minutes; selftest=no leaves it out. An hour or two: out of time is NOT TOLD. undersides carry=yes draw=<run> draws a kept one again
#   tune-measure.sh undersides carry=yes live=<run> [that run's own words; selftest=no]    THE LINES AS THE MAP WOULD GET THEM (eave_carry.py live), from a kept run's own files, against what it kept, foot for foot, and the time it takes (eave_same.py; docs/TWIN-TUNING.md 6.87 (8)). Nothing kept, no map touched
#   tune-measure.sh undersides carry=yes why=<run> [that run's own words]    TWO QUESTIONS OF A KEPT RUN OF IT (eave_why.py; what each answer means: docs/TWIN-TUNING.md 6.85 (14)): what the carried feet far from the lidar's edge are, line by line; where the edge of the rest of the held wall is lost; and the height between
#                         walks. The same search once more, and it says whether it is the same; then only told: no word, no drawing, and that run's own file stays as it is. Kept as eave-why-<run>.json (private). Its own self-test first, a minute or two (selftest=no leaves it out)
#   tune-measure.sh undersides carry=yes missed=<run> [that run's own words]    THE EDGES IT MISSED (eave_missed.py; the rule, frozen: docs/TWIN-TUNING.md 6.88; no number of it is a word): that run's search once more, held against what it kept (not the same: NO WORD, and red), then an edge that ONE walk shows by the building's name where its own depth
#                         points or measured edge bear it out, a carried edge stopped at a corner, and how far off a carried foot may lie. Kept as eave-missed-<run>.json (private; that run's own file stays as it is), drawn as twins/<walk>/edgelook-missed.json beside the other drawings. Its self-test first, some 7 minutes (selftest=no leaves it out)
#                         undersides carry=yes missed=yes draw=<run>: only its drawing, of a kept run of it. undersides carry=yes together=<run>+<run>+<run>: 6.88 (8)'s one word for three kept runs of it (the new walk's, the second lot's, the first's), a minute; nothing is searched
#                         undersides carry=yes missed=<run> show=<1 to 40> [that run's own words]    THE PHOTOS OF THE FEET STILL MISSED (eave_show.py; the owner's yes of 2026-12-28 to one batch of about 40, locked): the same run once more, and so many photos of those feet drawn with the wall and the lines on them. Kept as
#                         eave-show-<run>.tar (PRIVATE) and nothing else: the kept result of missed= and the page's drawings stay as they are; the log has counts, feet and inches
#                         undersides carry=yes locked=<run>[+<run>[+<run>]]: the tars of show= put into one file, locked with scan/tools/look-cert.pem (the public half of a key made for this batch alone): locked/batch.cms, the one file the workflow hands on as its artifact. Over 40 photos in all, no good certificate, or a lock that fails: no file. locked=try: a line of text and no picture, to see first that the way works
#                         ONE RUN AT A TIME: of two runs of a task that wait, GitHub drops the older, so each is started when the one before has ended. AFTER THE ONE BATCH IS OPENED: the artifact deleted, scan/tools/look-cert.pem taken off the default branch (locked= then refuses), the eave-show tars taken out of the bucket
#   tune-measure.sh undersides carry=yes missed=<run> pooled=yes [that run's own words]    HOW FAR OUT A THING STANDS, INSIDE ONE PHOTO, ADDED UP OVER THE PHOTOS (eave_pooled.py; the rule, frozen: docs/TWIN-TUNING.md 6.89; no number of it is a word): that run's search once more (not the same: NO WORD, and red), then the phone's own depth at
#                         every height up every foot of held wall. Kept as eave-pooled-<run>.json (private) and nothing else: what missed= and carry=yes kept and the page's drawings stay as they are. Its self-test first, (7)'s own, some 3 minutes (selftest=no leaves it out). Its seventh row waits for the heights read by eye, which are not here
#                         undersides carry=yes pooledtogether=<run>+<run>+<run>: 6.89 (5)'s one word for three kept runs of it, a minute; nothing is searched
#                         undersides carry=yes missed=<run> count=yes [that run's own words]    THE COUNT OF "A WALL WITH AN EDGE" ASKED AGAIN (eave_count.py; the rule, frozen: docs/TWIN-TUNING.md 6.89 (8); no number of it is a word): that run's feet still missed once more, held against what the eye saw there: why the count gave them no line, a third answer
#                         beside "edge" and "missed" (a line by it, the wall's place not known), and how far the walls' own depth cells lie off the held line (6.89 (9) step 2, no word). Kept as eave-count-<run>.json (private) and nothing else: missed='s kept file and the page's drawings stay. undersides carry=yes count=yes together=<run>+<run>+<run>: (8)'s one word for three kept runs of it
#   tune-measure.sh onphoto made=<map> [selftest=yes]    can the walks' own picture from above be laid on the aerial photo without a hand (on_photo.py; docs/TWIN-TUNING.md 6.74, its rule)? From 40 planted moves, on the photo the map was
#                         traced on and on each NAIP, judged by the corners' laying the made map stands in (a map made with graph=<run> stands as that laying has it). It takes no number to turn: the rule was written first. Then the same photo 75 ft away, where nothing is right. pack= has to be a walk of the same lot as made= (the photos are asked for by its map). Kept as onphoto-<run>.json (private: it says how the lot lies)
#   tune-measure.sh pins  graph=<run>    how far off a thing pinned on each walk was put by the phone's own fix
#   tune-measure.sh plans ties=<photos run>    where the update's first step puts each walk, as it is and with the phone's size kept (PLAN_SIZED), judged by the photo ties
#                         new=<words, joined by +> as it is against the steps on trial of twin-onref.mjs (byshape, halfwalk, twocorners; docs/LIDAR-GATES.md rows 1 and 20); leftout=<graph run>: each walk placed on a reference of the others alone; spoil=yes beside it: the trial's walks with every
#                         corner's place on the map moved 10 ft, each its own way; other=<a walk of ANOTHER lot> beside it: the trial's walks asked of THAT lot's reference, where every one must be refused
#   tune-measure.sh lay [plans=<run>] [new=<words>]   all of it as the map's update does it (lay-walks.sh), kept as a graph (new=farties: photo_ties.py's `again`)
#   tune-measure.sh lay start=live [new=join] [keepback=<0 to 3>]    the same from where the LIVE map has each walk (2026-12-25, docs/TWIN-TUNING.md 6.70): the onref.json its last update kept with it, and those laid on an earlier night
#                         listed as such, just as the update does it. Nothing is written back. Where it stands down the walks are kept as they began, so that the ties it was kept back can still be counted. A solve that DIED or
#                         ran out of its hour, or ties too few to begin, is no standing down: VOID, nothing kept, and it is run again
#   tune-measure.sh plans ties=<photos run> graph=<lay run>[+<lay run>..] [from=<plans run>] live=yes    a laying against its start and against the live map, by the ties it was kept back when it was; those told apart by whether the live
#                         map has both their ends laid (it saw them), one or none (the fair ones), and of these the ones with every end laid by it or by the laying (the ones the rule asks); two runs or more (the shares of keepback=) are put together tie by tie
#                         beyond=<lay run>: of these, the ones within 10 s of no tie that other run had (docs/TWIN-TUNING.md 6.117 (14)): ties the repaired depth gave, set against a laying by the depth as it was
#   tune-measure.sh plans ties=<photos run> new=bytrail    NO CORNER READ (trail_start.py, 2026-12-25): each walk started from the phone's own Street View trail, beside where the corners put it; kept as a plans run
#   tune-measure.sh lay new=bytrail[+<words>] [was=<graph run>] [keepback=<0 to 3>] [wide=<run>]    the whole of it with every corner hidden: the starts, photo ties over that far a reach (photo_ties.py --wide 1),
#                         each walk placed as a whole by their vote or refused, then lay-walks.sh from there. was=: the CONTROL, the same laying from the corners with the same words and share, fetched only when all is laid, to
#                         judge by; with keepback= only the ties IT was kept back are fetched before (no placing in them), so that the same spots are kept back here, and one that stood down makes the run VOID.
#                         wide=<an earlier run of the same walks>: its far ties again, not looked for afresh (the starts are the same, and it is checked), and its kept-back ties put with this share's. Kept as trail-<run>.tar (and graph-<run>.tar)
#                         new=bytrail+secondlook[+<words>] (2026-12-26, docs/TWIN-TUNING.md 6.72 b, a new rule): the first look's ties are left to the vote whatever they say against the trail; what no photo placed is looked for among the photos of the walks that
#                         stand (second_look.py); and the laying is judged against the vote fairly (walk_graph.py by_vote). wide= then names a run made with the same word, whose second look serves again too, its log printed again. Judged at `first`, the placing before the control's spots are taken out, as well
#   tune-measure.sh later graph=<control lay run> [other=<another lot's pack>:<walk>[+<walk>..]] [ask=<walk>[+<walk>..]] [minutes=<n>] [new=<bends | notie | xfeat | trueother | shape>[+..]]    A WALK THE UPDATE LEAVES WITH NO PLACE, LOOKED FOR BY ITS PHOTOS (photo_place.py, 2026-12-26, docs/TWIN-TUNING.md 6.75), leave one out: each
#                         walk as if it were lost, every corner hidden, among the others where the control has them; with its own trail and with that hidden; judged by the control's place for it, nothing taken out. other=: walks of another
#                         lot asked of this one, each of which must be refused. ask=: these alone looked for, among the same others (a lot too long for one go). Kept as later-<run>.tar (where each was put; private) new=bends: each walk put both ways by the same ties, stiff and bent by them (path_bend.py)
#                         new=notie (2026-12-27): why a spot has no photo tie, lines NO TIE, two a walk and two for the lot; it places nothing and changes no verdict. By itself each walk is looked for one way and not two: a short run, and the pass rule is not told by it (other= tells it nothing, and is best left out).
#                         Its pairs are at most 6 a photo and walk from both sides, 89,000 on the second lot and 227,000 on the first (most are had already): at 3,100 a minute, the slowest run so far, 30 and 75 min on top of what the whole bench took (143 and 93 min, both ways and with the other lot): within minutes=270 on either
#                         new=xfeat, or with the others by + in any order (2026-12-27, docs/TWIN-TUNING.md 6.79; `later new=bends+xfeat` is the run it is judged by): where a place has been named all the pairs about it are asked, not 4,000, and what SIFT makes nothing of is put to a light matcher too (match_trial.py's XFeat, its weights fetched as match has them;
#                         torch is installed by the workflow for this word). It ends itself by minutes= (290 unless said), in the middle of a walk if it must: what was not asked is not told. Its own part of the self-test is run first
#                         new=trueother, or with the others by + in any order (2026-12-28, docs/TWIN-TUNING.md 6.81): in every vote (trail_start.py vote) another place is a rival only if, made good on its own ties by the winner's own steps, it still stands 6 ft or 12 degrees away. It frees nothing where a tie with half as much to say is that far off AT ITS OWN SPOT, nor where the ties that agree are of two minds (minds): without those two it let wrong places through. What only the word let through is put down BENT, never stiff (photo_place.py put), so it wants bends beside it: `later new=bends+trueother`. And lines PUT DOWN AND NOT KEPT say, of each stretch
#                         the vote placed that has no place in whole or in part, how long and which step took it out. Judged by the same run without the word. lay knows it too, where a vote is asked there: beside bytrail (each walk's start, and the second look's) or photoplace; with neither it does nothing. The map's update does not pass it on
#                         new=bends+shape, or with the others but xfeat (2026-12-29, docs/TWIN-TUNING.md 6.91 (8) 6; the arm SHAPE of 6.92 (4) 2, `new=bends` being the arm PLAIN): a walk put()'s first guard refuses (no trail of its own bears it out) is asked of the others' shape where graph= lays them (shape-witness.mjs ask, told only), and let through where that bears it out, for the stretches it keeps;
#                         a walk of another lot too, on this lot's whole shape. Lines SHAPE. Each walk's points are set aside before its corners are hidden (photo_place.py aside: when its start ends goes with the corners). Its own part of the self-test is run first, node and all, two and a half minutes. Some minutes beside minutes=, half an hour at the most
#   tune-measure.sh match graph=<control lay run> other=<another lot's pack>:<walk>[+<walk>..] [arms=<aliked | xfeat | disk>[+..]] [minutes=<n>] [selftest=yes]    ANOTHER MATCHER BETWEEN TWO WALKS' PHOTOS (match_trial.py, 2026-12-27, docs/TWIN-TUNING.md 6.78): the pairs of photos about a lost walk's
#                         untied spots, pairs SIFT ties, and pairs that cannot be of one place (other= is needed for half of those), put to SIFT and to each arm; the rule's five bars for each. It places nothing. Fetched as later has it. One lot a run; arms= asks some of them: the pairs are the same whatever arms are asked. Kept as match-<run>.tar (private)
#   tune-measure.sh lay start=live lose=<walk> was=<the same laying without it> new=join+photoplace[+bends]   (6.75's bar 5) that walk's place, laid file and corners taken away on this machine: is it found by its photos and laid, and how far does every walk then stand from where <was> has it
#   tune-measure.sh lay start=live new=join+photoplace small=<replay>[+<replay>]   (6.92 (4) 4) a replay the photos found, laid by the update's own road, its pictures those `names` made small; walks= names the six and it
#   tune-measure.sh bears placed=<a run of later> graph=<the control it was judged by> way=<with-bent | none-bent> [within=none] ask=<walk>[+<walk>..] strangers=<walk of another lot>[+..] [told=yes] [minutes=300] [selftest=<long | no>]    DOES THE SHAPE BEAR IT OUT? (shape-witness.mjs, 2026-12-29; the rule, frozen: docs/TWIN-TUNING.md 6.91.)
#                         Placings by photos that <placed> kept, asked of the shape of the OTHER walks where <graph> has them: no photo is matched, nothing is placed or moved, no lidar is read. walks: the lot's (all that stand, and the asked). within=none: only the feet that run's stiff way with the trail hidden gave a place (then
#                         a piece is asked, 160 squares). Each asked walk also moved 10, 20 and 30 ft and turned 10 and 20 degrees, 28 ways, and the same with its right place
#                         hidden from the other places; of a walk placed in two stretches or more, each stretch moved alone, 24 ways; strangers= at their best place here, whole and in pieces of 300 ft. told=yes: neither of these, and in no word (ask= may be left out: all of walks that run placed). A placing that is not there, or
#                         a walk that graph did not lay, ends it red. Kept as shape-witness-<run>.json (counts, shares, feet). Its self-test's quick part runs first, under a minute; selftest=long: all of it, some ten minutes more
#   tune-measure.sh bears why=yes graph=<lay run | live> [placed=<run of later> way=<with-bent | none-bent> ask=<walk>[+<walk>..]: those walks where their photos put them against where the graph has them]    where the walks lie, do they see the same things: every stretch against every other walk (stretch-why.mjs; causes only, in no rule)
#   tune-measure.sh bears why=height graph=<lay run> strangers=<walks of another lot> | why=height together=<second lot's run>+<first lot's>    the height a place is tried at, as it was and by the ground there (near-height.mjs; docs/TWIN-TUNING.md 6.93)
#   tune-measure.sh bears why=apart graph=<lay run | live> [causes=yes] | why=apart together=<second lot's run>+<first lot's>    a stretch no photo tied that the other walks say no to: which go, does the phone find the lot's other walks as well without them, what goes with them (apart.mjs; docs/TWIN-TUNING.md 6.94)
#   tune-measure.sh bears why=last graph=<ln1 | lv11> | why=last together=<second lot's run>+<first lot's>    while walking, the phone's place by its last 60 m held by the whole walk, against today's (last-stretch.mjs; docs/TWIN-TUNING.md 6.95)
#   ... why=last sure=yes graph=<..> | why=last sure=yes together=<..>+<..>    the same, the last stretch taken only where it clearly fits better than the whole walk's place (last-sure.mjs; 6.96)
#   tune-measure.sh bears together=<run>+<run>    the one word of the rule from the first lot's run and the second's
#   (graph=<run> beside ground's words: the walks as that has them; beside=yes beside ground's or lidar's, 2026-12-25: what is left out for want of the lidar, counted beside the answer)
#   tune-measure.sh replays step=cameras | step=a clean=<run> [finished=yes|no] [second=yes] [beside=<depth run>] | step=judge later=<run> tie=<run> [arm=shape] | step=vp graph=<run> tie=<run>    THE TWO VIDEO CAPTURES REPLAYED THROUGH THE APP, READ BY
#                         THEIR OWN VIDEO (replay_read.py; the text, frozen: docs/TWIN-TUNING.md 6.92; no number of it is a word). cameras: where the kept solves put the captures' frames, once, kept as video-cams.npz. a: (3)'s table and word of ONE replay; kept as replay-<walk>.json,
#                         walk-<walk>-<run>.npz, depth-<run>.npz; whether the page's log says FINISHED is read from the walk's summary unless finished= says it. judge: what `later graph=<run> new=bends other=.. ask=..` made of them, by the video's cameras, and the one word of both. vp: they
#                         are put beside that graph's walks where the video has them, a BENCH PRINT: the run's name begins with vp, and only a run of undersides, edges or eaves so named may read it. All of it private
#   tune-measure.sh depth  clean=<run> placed=<run> [bent=yes] [lockbox=yes]
# Any of them: selftest=yes, the tool proved on its made-up yards first.
# learn: the walks the ground rule is read from: as the pack has them, or moved again by the bench's own mover with the
# old pictures' grids put back (mend), or put back and the rest left out (drop). made= must be a map made the same way.
set -uo pipefail
WHAT="$1"; shift
CLEAN=""; TIE=""; PLACED=""; MADE=""; LEARN=drop; LEVEL=""; SURE=""; RULE=""; EVID=""; ONLY=""; AIRR=""; PHOTO=""; LOCKBOX=""; BENT=""; SELF=""; ASIDE=()
# (docs/TWIN-TUNING.md 6.92 (4) 5: a run named vp.. of the roof edges may read a graph whose replays their own video placed. Every other task, and every other name, is refused it: tune-graph-in.sh, tune-r2.mjs)
unset VP_BENCH REPLAYS; case "$WHAT:${RUN:-}" in undersides:vp*|edges:vp*|eaves:vp*) export VP_BENCH=yes; [[ " $* " != *" look=yes "* ]] || { echo "a run named vp.. draws nothing beside a walk's photos: no look=yes"; exit 1; } ;; esac
if [ "$WHAT" = replays ]; then   # the two video captures replayed through the app, read by their own video (replay_read.py; docs/TWIN-TUNING.md 6.92 (3), (4)); no number of the text is a word here
  STEP=""; END=""; SEC=""; BES=""; GR=""; LATER=""; ARM=plain; for w in "$@"; do case "$w" in step=*) STEP="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; graph=*) GR="${w#*=}" ;; later=*) LATER="${w#*=}" ;; beside=*) BES="${w#*=}" ;; finished=yes|finished=no) END="${w#*=}" ;; second=yes) SEC=--second ;; arm=plain|arm=shape) ARM="${w#*=}" ;; *) echo "replays: not a word it knows: $w"; exit 1 ;; esac; done
  [[ "$STEP" =~ ^(cameras|a|judge|vp)$ ]] || { echo "replays step=<cameras | a | judge | vp>"; exit 1; }; for v in "$CLEAN" "$TIE" "$GR" "$LATER" "$BES"; do [[ "$v" =~ ^[a-z0-9]{0,20}$ ]] || { echo "a run's name: small letters and figures"; exit 1; }; done; TIE="${TIE:-$CLEAN}"
  python -I scan/tools/replay_read.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; cut -c1-890 self.txt
  if [ "$STEP" = cameras ]; then     # (cam-1 and cam-2 were read by the workflow's own step, replay-cams-get.sh)
    python -I scan/tools/replay_read.py cams video-cams.npz cam-1 cam-2 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s video-cams.npz ] || exit 1; node scan/tools/tune-r2.mjs put video-cams.npz; exit $?; fi
  [ -n "${ASKED:-}" ] || { echo "walks=<the replays, by id>"; exit 1; }; mkdir -p work; node scan/tools/tune-r2.mjs get work video-cams.npz > /dev/null || { echo "first: replays step=cameras"; exit 1; }
  for W in ${ASKED//,/ }; do rm -rf got-raw; node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null; ls got-raw/raw-"$W".tar.* > /dev/null 2>&1 || { echo "$W: not packed yet (task pack)"; exit 1; }; cat got-raw/raw-"$W".tar.* | tar -xf - -C work; rm -rf got-raw
    C=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("replayOf") or "")' "work/raw-$W/meta.json"); [[ "$C" =~ ^[0-9]{13}$ ]] || { echo "$W: it does not say it is a replay: nothing read"; exit 1; }; export REPLAYS="${REPLAYS:+$REPLAYS,}$W:$C"
    [ "$STEP" = a ] || node scan/tools/tune-r2.mjs get work "replay-$W.json" > /dev/null || { echo "$W: its step=a first"; exit 1; }; done
  if [ "$STEP" = a ]; then           # (3): the clock, the path, the pictures, then the depth by tune_depth.py with the video's cameras; the table and its word. One walk a run, for each has a word of its own
    [[ "$ASKED" =~ ^[0-9]{13}$ ]] || { echo "step=a: one replay a run"; exit 1; }; W="$ASKED"; [ -n "$CLEAN" ] || { echo "step=a clean=<run> [finished=yes|no] [second=yes] [beside=<depth run>]"; exit 1; }
    if [ -z "$END" ]; then npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true; npx wrangler d1 execute lawn-scan --remote --json --command="SELECT json FROM walks WHERE id='$W'" > work/said.json 2> /dev/null || rm -f work/said.json; fi      # (whether the page's own log says FINISHED: in the walk's summary, which stays here)
    echo "=============================================================="; H=(); [ -z "$END" ] || H=(--finished "$END"); [ ! -s work/said.json ] || H=(--log work/said.json)
    python -I scan/tools/replay_read.py read work "$W" work/video-cams.npz "$RUN" "${H[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "IT ENDED BEFORE ITS WORD: NOT TOLD"; exit 1; }; rm -f work/said.json; B=()
    if [ -f "work/walk-$W-$RUN.npz" ]; then
      if ! node scan/tools/tune-r2.mjs get work "lag-$W.npz" > /dev/null 2>&1; then python -I scan/tools/tune_lag.py "work/raw-$W" "work/raw-$W" "work/lag-$W.npz" 2>&1 | cut -c1-890 > lag.txt; [ -f "work/lag-$W.npz" ] || { tail -2 lag.txt; echo "its depth's own frames were not found"; }; fi
      for f in "$CLEAN-clean.npz" "$CLEAN-clean.json" "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz"; do node scan/tools/tune-r2.mjs get work "$f" > /dev/null || { echo "not kept: $f"; exit 1; }; done
      python -I scan/tools/tune_depth.py work "work/depth-$RUN.npz" --walks "$W" --run "$RUN" --clean "$CLEAN" 2>&1 | cut -c1-890; fi
    if [ -n "$BES" ]; then node scan/tools/tune-r2.mjs get work "depth-$BES.npz" > /dev/null && B=(--beside "work/depth-$BES.npz") || echo "(not kept: depth-$BES)"; fi
    echo "=============================================================="; python -I scan/tools/replay_read.py word work "$W" "$RUN" "work/depth-$RUN.npz" "${B[@]}" $SEC 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "IT ENDED BEFORE ITS WORD: NOT TOLD"; exit 1; }
    F=("work/replay-$W.json"); for f in "work/walk-$W-$RUN.npz" "work/depth-$RUN.npz"; do [ ! -f "$f" ] || F+=("$f"); done; node scan/tools/tune-r2.mjs put "${F[@]}"; exit $?
  fi
  [ -n "$TIE" ] && node scan/tools/tune-r2.mjs get got "$TIE-twin-map.json" > /dev/null || { echo "tie=<run>"; exit 1; }; echo "=============================================================="
  if [ "$STEP" = judge ]; then       # (4) 3: what a run of `later` made of them, by the video's cameras; the one word of both
    [ -n "$LATER" ] && node scan/tools/tune-r2.mjs get got "later-$LATER.tar" > /dev/null || { echo "step=judge later=<run> tie=<run> [arm=shape]"; exit 1; }; tar -xf "got/later-$LATER.tar"
    python -I scan/tools/replay_read.py judge work "$RUN" later-work --tie "got/$TIE-twin-map.json" --arm "$ARM" ${ASKED//,/ } 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  # (4) 5: beside the walks as that graph has them, the replays where their own video has them. Kept as graph-vp..: tune-r2.mjs gives it to a run named vp.. of the roof edges alone
  [[ "$RUN" == vp* && -n "$GR" ]] || { echo "step=vp graph=<run> tie=<run>, and the run's name begins with vp"; exit 1; }; node scan/tools/tune-r2.mjs get got "graph-$GR.tar" > /dev/null || exit 1; mkdir was; tar -xf "got/graph-$GR.tar" -C was
  for W in ${ASKED//,/ }; do R=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("run") or "")' "work/replay-$W.json"); node scan/tools/tune-r2.mjs get work "walk-$W-$R.npz" > /dev/null || { echo "$W: its laying of step a is not kept"; exit 1; }; done
  rm -rf graph; python -I scan/tools/replay_read.py vp work "$RUN" was/graph graph --tie "got/$TIE-twin-map.json" ${ASKED//,/ } 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; tar -cf "graph-$RUN.tar" graph; node scan/tools/tune-r2.mjs put "graph-$RUN.tar"; exit $?
fi
if [ "$WHAT" = graph ]; then
  GRIDS=yes; KN=(); TRY=(); for w in "$@"; do case "$w" in try=*) TRY+=("${w#try=}") ;; ties=*) node scan/tools/tune-r2.mjs get got "ties-${w#*=}.npz" > /dev/null || exit 1; KN+=(--ties "got/ties-${w#*=}.npz") ;; grids=no) GRIDS="" ;; anyway=yes) KN+=(--anyway) ;; selftest=yes) python -I scan/tools/walk_graph.py --selftest 2>&1 | tail -3 | cut -c1-890 ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; esac; done
  ARGS=(); [ -n "${ASKED:-}" ] || WALKS="$FIVE"
  node scan/tools/twin-r2.mjs parts "$PACK" m1 meta.json | tail -1; npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
  node scan/tools/lidar-built.mjs m1 m1-lidar.json | cut -c1-300
  if [ -n "$GRIDS" ]; then node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.rdepth' '*/key-*.sem' '*/grids-mended.json' 2> /dev/null || true; rm -rf pack; fi
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw
    if node scan/tools/tune-r2.mjs get got "lag-$W.npz" > /dev/null; then ARGS+=(--walk "raw-$W" "got/lag-$W.npz"); [ -d "pics/m1-$W" ] && ARGS+=("pics/m1-$W"); else ARGS+=(--walk "raw-$W" -); fi
  done
  echo "=============================================================="
  # try=<name>:<knob>=<v>,<knob>=<v>: the same walks once more for each, kept as graph-<run><name>.tar; of each only the lines that judge it
  if [ ${#TRY[@]} -gt 0 ]; then
    for T in "${TRY[@]}"; do
      N="${T%%:*}"; Q=(); for k in $(echo "${T#*:}" | tr ',' ' '); do [[ "$k" == *=* ]] && Q+=("--${k%%=*}" "${k#*=}"); done; rm -rf graph; echo "== $N: ${Q[*]}"
      python -I scan/tools/walk_graph.py graph "${ARGS[@]}" "${KN[@]}" "${Q[@]}" 2>&1 | grep -E "THE PHOTOS|UPRIGHT|, GROUND|HALVES|THE GROUND, one|LEFT OUT|BELIEVE|Error|Trace|^  File|OUT \\(" | cut -c1-560
      [ -f graph/graph.json ] && tar -cf "graph-$RUN$N.tar" graph && node scan/tools/tune-r2.mjs put "graph-$RUN$N.tar"
    done; exit 0
  fi
  python -I scan/tools/walk_graph.py graph "${ARGS[@]}" --lidar m1-lidar.json "${KN[@]}" 2>&1 | cut -c1-890
  [ -f graph/graph.json ] || exit 1
  tar -cf "graph-$RUN.tar" graph; node scan/tools/tune-r2.mjs put "graph-$RUN.tar"; exit 0
fi
if [ "$WHAT" = lot ]; then     # a graph's walks set on the lidar's roofs by one move (lot_on_lidar.py), kept as graph-<run>.tar
  G=""; MORE=(); for w in "$@"; do case "$w" in graph=*) G="${w#*=}" ;; try=yes) MORE+=(--try) ;; esac; done; [[ "$G" =~ ^[a-z0-9]{1,20}$ ]] || { echo "graph=<run>"; exit 1; }
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"
  node scan/tools/tune-r2.mjs get got "graph-$G.tar" > /dev/null || exit 1; tar -xf "got/graph-$G.tar"
  node scan/tools/twin-r2.mjs parts "$PACK" m1 meta.json | tail -1; npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true; node scan/tools/lidar-built.mjs m1 m1-lidar.json | cut -c1-300
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.rdepth' '*/key-*.sem' '*/grids-mended.json' 2> /dev/null || true; rm -rf pack; ARGS=()
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw
    if node scan/tools/tune-r2.mjs get got "lag-$W.npz" > /dev/null; then ARGS+=(--walk "raw-$W" "got/lag-$W.npz"); [ -d "pics/m1-$W" ] && ARGS+=("pics/m1-$W"); else ARGS+=(--walk "raw-$W" -); fi
  done
  echo "=============================================================="
  python -I scan/tools/lot_on_lidar.py graph m1-lidar.json "${ARGS[@]}" "${MORE[@]}" 2>&1 | cut -c1-890
  tar -cf "graph-$RUN.tar" graph; node scan/tools/tune-r2.mjs put "graph-$RUN.tar"; exit 0
fi
if [ "$WHAT" = photos ]; then
  KN=(); PLACED=""; for w in "$@"; do case "$w" in placed=*) PLACED="${w#*=}" ;; selftest=yes) python -I scan/tools/photo_ties.py --selftest 2>&1 | tail -3 | cut -c1-890 ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; esac; done
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg'; rm -rf pack; ARGS=(); PL=()
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got "raw-$W.tar.*" > /dev/null || exit 1; cat got/raw-$W.tar.* | tar -xf -; rm -rf got
    # (a walk whose old pictures could not be mended has no depth of its own to give: its photos are tied by the other's)
    G="mend-$W"; if node scan/tools/tune-r2.mjs get got "mend-$W.tar" > /dev/null; then tar -xf "got/mend-$W.tar"; rm -rf got; else G="-"; echo "  $W: no mended depth"; fi
    P="pics/m1-$W"; [ -d "$P" ] || P="raw-$W"; ARGS+=(--walk "raw-$W" "$P" "$G")
    [ -n "$PLACED" ] && node scan/tools/tune-r2.mjs get placed "walk-$W-$PLACED.npz" > /dev/null && PL+=("placed/walk-$W-$PLACED.npz")
  done
  echo "=============================================================="
  python -I scan/tools/photo_ties.py "ties-$RUN.npz" "${ARGS[@]}" "${KN[@]}" 2>&1 | cut -c1-890
  [ -f "ties-$RUN.npz" ] || exit 1
  node scan/tools/tune-r2.mjs put "ties-$RUN.npz"
  [ ${#PL[@]} -gt 0 ] && python -I scan/tools/tune_ties.py "ties-$RUN.npz" "${PL[@]}" 2>&1 | cut -c1-890; exit 0
fi
if [ "$WHAT" = match ]; then     # (its own words; the rest of them, and all that is fetched, are later's just below)
  ARMS=aliked,xfeat,disk; MSELF=""; Q=(minutes=290); for w in "$@"; do case "$w" in arms=*) ARMS="${w#*=}"; ARMS="${ARMS//+/,}" ;; selftest=yes) MSELF=yes ;; graph=*|other=*|minutes=*) Q+=("$w") ;; *) echo "match: not a word it knows: $w"; exit 1 ;; esac; done; set -- "${Q[@]}"
  [[ "$ARMS" =~ ^(aliked|xfeat|disk)(,(aliked|xfeat|disk))*$ ]] || { echo "arms=<aliked | xfeat | disk>[+..]"; exit 1; }
  python -I scan/tools/match_trial.py fetch match-weights 2>&1 | tail -3 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "VOID: the weights could not be had: nothing run."; exit 1; }
  if [ -n "$MSELF" ]; then python -I scan/tools/match_trial.py --selftest --weights match-weights > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; cut -c1-890 self.txt; fi
fi
if [ "$WHAT" = later ] || [ "$WHAT" = match ]; then
  SMALL=""; GR=""; OT=""; ASK=""; MIN=270; MSAID=""; for w in "$@"; do case "$w" in small=*) SMALL="${w#*=}"; [[ "$WHAT" = later && "$SMALL" =~ ^[0-9]{13}([+][0-9]{13})*$ ]] || { echo "small=<replay>[+<replay>]: later alone"; exit 1; } ;; graph=*) GR="${w#*=}" ;; other=*) OT="${w#*=}" ;; ask=*) ASK="${w#*=}"; ASK="${ASK//+/,}" ;; minutes=*) MIN="${w#*=}"; MSAID=yes ;; new=*) export TUNE_NEW="${w#*=}"; TUNE_NEW="${TUNE_NEW//+/,}"; N=",$TUNE_NEW,"; for k in bends notie xfeat trueother shape; do N="${N/,$k,/,}"; done; [ "$N" = , ] || { echo "later: not a word it knows: $w"; exit 1; } ;; selftest=yes) SELF=yes ;; *) echo "later: not a word it knows: $w"; exit 1 ;; esac; done
  XF=""; [[ ",${TUNE_NEW:-}," == *,xfeat,* ]] && [ "$WHAT" = later ] && XF=yes; [ -z "$XF" ] || [ -n "$MSAID" ] || MIN=290
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$GR" =~ ^[a-z0-9]{1,20}$ && "$MIN" =~ ^[0-9]{1,3}$ && "$ASK" =~ ^[0-9,]*$ && "$OT" =~ ^([0-9]+:[0-9]+(\+[0-9]+)*)?$ ]] || { echo "graph=<control lay run> [other=<pack>:<walk>+<walk>..] [minutes=<n>] [new=<bends | notie | xfeat | trueother | shape>[+..]]"; exit 1; }
  SH=""; [[ ",${TUNE_NEW:-}," == *,shape,* ]] && [ "$WHAT" = later ] && SH=yes; [ -z "$SH" ] || { [[ ",$TUNE_NEW," == *,bends,* ]] && [ -z "$XF" ]; } || { echo "new=shape wants bends beside it (the guard it answers is the bent way's), and not xfeat (docs/TWIN-TUNING.md 6.91 (7): SIFT alone)"; exit 1; }
  node scan/tools/tune-r2.mjs get got-was "graph-$GR.tar" > /dev/null || { echo "VOID: the control $GR kept no graph: nothing to judge by, nothing run."; exit 1; }; tar -xf "got-was/graph-$GR.tar" -C got-was
  # (new=xfeat: the light matcher beside SIFT where a place has been named: its weights, and the word proved on a made-up yard with a stand-in for it, before anything else is fetched)
  if [ -n "$XF" ]; then
    python -I scan/tools/match_trial.py fetch match-weights 2>&1 | tail -3 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "VOID: the weights could not be had: nothing run."; exit 1; }
    python -I scan/tools/photo_place.py --selftest xfeat > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; cut -c1-890 self.txt
  fi
  # (new=shape: the others' shape asked where no trail bears a walk out: proved on made-up yards, through node as it runs, before a walk is fetched; and a graph whose replays their own video placed is refused, as tune-graph-in.sh refuses it)
  if [ -n "$SH" ]; then
    ! grep -l '"video-placed"' got-was/graph/*.json > /dev/null 2>&1 && [ ! -f got-was/graph/vp.json ] || { echo "VOID: the graph $GR holds a walk its own video placed, a bench print: nothing run."; exit 1; }
    python -I scan/tools/photo_place.py --selftest shape > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; cut -c1-890 self.txt; rm -rf shape-raw
  fi
  # (new=bends: each walk put both ways by the same ties, stiff and bent by them (path_bend.py), each with its WHY lines and the pass rule)
  if [[ ",${TUNE_NEW:-}," == *,bends,* ]]; then python -I scan/tools/path_bend.py --selftest > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; cut -c1-890 self.txt; fi
  if [ -n "$SELF" ]; then python -I scan/tools/photo_place.py --selftest > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; cut -c1-890 self.txt; fi
  ARGS=(); OTHERS="${OT#*:}"; [ -n "$OT" ] || OTHERS=""
  # (match: a walk of this very lot among the other's would count true ties as fooled, and close a good matcher)
  if [ "$WHAT" = match ] && [ -n "$OT" ]; then [ "${OT%%:*}" != "$PACK" ] || { echo "VOID: other= names this lot's own pack: nothing run."; exit 1; }
    for W in ${OTHERS//+/ }; do if [[ ",$WALKS," == *",$W,"* ]] || [ -f "got-was/graph/graph-$W.json" ]; then echo "VOID: $W, named as another lot's, is a walk of this one: nothing run."; exit 1; fi; done; fi
  for WAY in walk other; do
    if [ $WAY = walk ]; then P="$PACK"; L="${WALKS//,/ }"; else P="${OT%%:*}"; L="${OTHERS//+/ }"; fi; [ -n "$L" ] || continue
    # (NO PICTURES IS NOT A REFUSAL: with the other lot's pack missing every walk of it was "refused, rightly" and the bench passed, 2026-12-26)
    node scan/tools/study-r2.mjs get "$P" pack | tail -1; mkdir -p "pics-$WAY"; cat pack/study-pack-* 2> /dev/null | tar -xf - -C "pics-$WAY" --wildcards '*/key-*.jpg' 2> /dev/null || { echo "VOID: the pack named for $([ $WAY = walk ] && echo "this lot" || echo "the other lot") could not be had or read: nothing run."; exit 1; }; rm -rf pack
    for W in $L; do
      C=0; node scan/tools/tune-r2.mjs get got "raw-$W.tar.*" > /dev/null || C=1; if [ "$WHAT" = match ] && ! ls got/raw-$W.tar.* > /dev/null 2>&1; then echo "VOID: walk $W could not be had from the bucket: nothing run."; exit 1; fi; [ "$C" = 0 ] || exit 1; cat got/raw-$W.tar.* | tar -xf -; rm -rf got; [ -z "$SH" ] || python -I scan/tools/photo_place.py aside "raw-$W" shape-raw || exit 1; python -I scan/tools/trail_start.py blind "raw-$W" || exit 1
      G="mend-$W"; if node scan/tools/tune-r2.mjs get got "mend-$W.tar" > /dev/null; then tar -xf "got/mend-$W.tar"; rm -rf got; else G="-"; echo "  $W: no mended depth"; fi
      if [ $WAY = walk ] && [[ "+$SMALL+" == *"+$W+"* ]]; then      # (small=: a replay, in no pack: its pictures as `names` made them small, 6.92 (2) 5, and its own depth, which needs no mending)
        node scan/tools/tune-r2.mjs get got "small-$W.tar" > /dev/null && [ -s "got/small-$W.tar" ] || { echo "VOID: $W has no small pictures yet (task names): nothing run."; exit 1; }; mkdir -p pics-small; tar -xf "got/small-$W.tar" -C pics-small; rm -rf got "pics-$WAY/m1-$W"; mv "pics-small/small-$W" "pics-$WAY/m1-$W"
        [ "$G" != "-" ] || { G="own-$W"; mkdir -p "$G"; find "raw-$W" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$W"/keys-*.json "$G/"; echo "  $W: a replay, its small pictures and its own depth"; }
      fi
      I=$(ls -d "pics-$WAY"/m*-"$W" 2> /dev/null | head -1); [ -n "$I" ] && ls "$I"/key-*.jpg > /dev/null 2>&1 || { echo "VOID: $W has no pictures in that pack: nothing run."; exit 1; }; ARGS+=("--$WAY" "raw-$W" "$I" "$G")
      if [ $WAY = walk ]; then if [ -f "got-was/graph/graph-$W.json" ]; then mkdir -p "plan-was/$W"; cp "got-was/graph/graph-$W.json" "plan-was/$W/onref.json"; else echo "  $W: the control $GR has no place for it: asked, and not judged"; fi; fi
    done
  done; mkdir -p plan-was
  echo "=============================================================="
  if [ "$WHAT" = match ]; then
    [ -n "$OT" ] || echo "NO WALK OF ANOTHER LOT (other=): half of the pairs that cannot be of one place are lacking, and bar 1 of the rule is not told."
    # (it ends itself by minutes=; should it hang all the same, it is ended while there is still time to keep what is done; line by line, so that the last matcher's bars are not lost with it)
    END=$((10#$MIN + 25)); [ "$END" -le 315 ] || END=315
    timeout -k 60 "${END}m" python -I scan/tools/match_trial.py trial plan-was match-work "${ARGS[@]}" --weights match-weights --arms "$ARMS" --minutes "$MIN" 2>&1 | stdbuf -oL cut -c1-890; C="${PIPESTATUS[0]}"; [ "$C" = 0 ] || echo "VOID: THE TRIAL DID NOT FINISH (what is above stands for the arms it names)."
    rm -rf match-work/trails; tar -cf "match-$RUN.tar" match-work; node scan/tools/tune-r2.mjs put "match-$RUN.tar"; exit "$C"
  fi
  [ -n "$OT" ] || echo "NO WALK OF ANOTHER LOT IS ASKED (other=): bar b of the rule is not told by this run."
  # (the bars of docs/TWIN-TUNING.md 6.75, by the lot and not by a word: nobody chooses them with the numbers in hand)
  BARS=12,24,24; for W in ${FIVE//,/ }; do if [[ ",$WALKS," == *",$W,"* ]]; then BARS=8,15,15; fi; done      # (by any walk of the lot's: a new one named first had it judged by the other lot's looser bars, seen 2026-12-27 before any such run)
  # (xfeat ends itself by minutes=; should it hang all the same it is ended while there is still time to keep what is done, and its lines are said as they come)
  RUNNER=(); OUT=(cut -c1-890); if [ -n "$XF" ]; then END=$((10#$MIN + 25)); [ "$END" -le 305 ] || END=305; RUNNER=(timeout -k 60 "${END}m"); OUT=(stdbuf -oL cut -c1-890); ARGS+=(--weights match-weights); fi
  [ -z "$SH" ] || ARGS+=(--shape shape-raw)
  "${RUNNER[@]}" python -I scan/tools/photo_place.py later plan-was later-work "${ARGS[@]}" ${ASK:+--ask "$ASK"} --minutes "$MIN" --bars "$BARS" 2>&1 | "${OUT[@]}"; C="${PIPESTATUS[0]}"; [ "$C" = 0 ] || echo "VOID: THE BENCH DID NOT FINISH (what is above stands for the walks it names)."
  rm -rf later-work/trails; tar -cf "later-$RUN.tar" later-work; node scan/tools/tune-r2.mjs put "later-$RUN.tar"; exit "$C"
fi
if [ "$WHAT" = bears ]; then    # does the shape bear out a walk its photos placed (shape-witness.mjs; docs/TWIN-TUNING.md 6.91)? A print: nothing is placed
  PL=""; GR=""; WAY=""; ASK=""
  if [ "${1:-}" = why=height ]; then      # the height a place is tried at, as it was and by the ground there (near-height.mjs; the rule: docs/TWIN-TUNING.md 6.93)
    shift; FAR=""; TOG=""; for w in "$@"; do case "$w" in graph=*) GR="${w#*=}" ;; strangers=*) FAR="${w#*=}"; FAR="${FAR//+/,}" ;; together=*) TOG="${w#*=}" ;; *) echo "bears why=height: not a word it knows: $w"; exit 1 ;; esac; done
    if [ -n "$TOG" ]; then [[ "$TOG" =~ ^[a-z0-9]{1,20}\+[a-z0-9]{1,20}$ ]] || { echo "together=<second lot's run>+<first lot's>"; exit 1; }; KS=(); for k in ${TOG//+/ }; do node scan/tools/tune-r2.mjs get got "near-height-$k.json" > /dev/null || { echo "VOID: nothing kept of $k"; exit 1; }; KS+=("got/near-height-$k.json"); done; node scan/tools/near-height.mjs --read "${KS[@]}"; exit; fi
    [[ -n "${ASKED:-}" && "$GR" =~ ^[a-z0-9]{1,20}$ && "$FAR" =~ ^[0-9]+[0-9,]*$ ]] || { echo "walks: the lot's; why=height graph=<lay run> strangers=<walks of another lot>"; exit 1; }
    for W in ${FAR//,/ }; do [[ ",$WALKS," != *",$W,"* ]] || { echo "VOID: $W, named as another lot's, is among the lot's own: nothing run."; exit 1; }; done; node scan/tools/near-height.mjs --selftest || exit 1; mkdir far
    for W in ${WALKS//,/ } ${FAR//,/ }; do IN=.; [[ ",$FAR," != *",$W,"* ]] || IN=far; node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - -C "$IN" || exit 1; rm -rf got-raw "$IN/raw-$W/onref.json"; done
    bash scan/tools/tune-graph-in.sh "$GR" . || { echo "VOID: the graph $GR could not be had: nothing run."; exit 1; }
    IN=(); for W in ${WALKS//,/ }; do if [ -s "raw-$W/onref.json" ]; then IN+=("raw-$W"); else echo "  $W: the graph $GR did not lay it: passed over."; fi; done; echo "=============================================================="
    node --max-old-space-size=6000 scan/tools/near-height.mjs "near-height-$RUN.json" "${IN[@]}" --far far/raw-* --on "$GR" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; node scan/tools/tune-r2.mjs put "near-height-$RUN.json"; exit
  fi
  if [ "${1:-}" = why=apart ]; then      # a stretch no photo tied that the other walks say no to (apart.mjs; the rule: docs/TWIN-TUNING.md 6.94)
    shift; TOG="" CAUSES=""; for w in "$@"; do case "$w" in graph=*) GR="${w#*=}" ;; causes=yes) CAUSES=yes ;; together=*) TOG="${w#*=}" ;; *) echo "bears why=apart: not a word it knows: $w"; exit 1 ;; esac; done
    if [ -n "$TOG" ]; then [[ "$TOG" =~ ^[a-z0-9]{1,20}\+[a-z0-9]{1,20}$ ]] || { echo "together=<second lot's run>+<first lot's>"; exit 1; }; KS=(); for k in ${TOG//+/ }; do node scan/tools/tune-r2.mjs get got "apart-$k.json" > /dev/null || { echo "VOID: nothing kept of $k"; exit 1; }; KS+=("got/apart-$k.json"); done; node scan/tools/apart.mjs --read "${KS[@]}"; exit; fi
    [[ -n "${ASKED:-}" && "$GR" =~ ^[a-z0-9]{1,20}$ ]] || { echo "walks: the lot's; why=apart graph=<lay run | live>"; exit 1; }
    node scan/tools/apart.mjs --selftest || exit 1; DS=()
    for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - || exit 1; rm -rf got-raw "raw-$W/onref.json"; DS+=("raw-$W"); done
    # (graph=live, as why=yes below: the onref.json its last update kept with each walk; one marked by the step is asked as if it were not)
    if [ "$GR" = live ]; then for W in ${WALKS//,/ }; do mkdir -p live-on; node scan/tools/twin-r2.mjs parts "$W" live-on onref.json > /dev/null 2>&1; [ ! -s live-on/onref.json ] || cp live-on/onref.json "raw-$W/"; rm -rf live-on; done
    else bash scan/tools/tune-graph-in.sh "$GR" . || { echo "VOID: the graph $GR could not be had: nothing run."; exit 1; }; fi
    IN=(); for D in "${DS[@]}"; do if [ -s "$D/onref.json" ]; then IN+=("$D"); else echo "  ${D#raw-}: the graph $GR did not lay it: passed over."; fi; done; echo "=============================================================="
    if [ -n "$CAUSES" ]; then node scan/tools/apart-why.mjs --selftest && node --max-old-space-size=6000 scan/tools/apart-why.mjs "${IN[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"; fi      # why the fix stands otherwise without it (6.94 (5)): a reading, nothing kept
    node --max-old-space-size=6000 scan/tools/apart.mjs "apart-$RUN.json" "${IN[@]}" --on "$GR" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; node scan/tools/tune-r2.mjs put "apart-$RUN.json"; exit
  fi
  if [ "${1:-}" = why=last ]; then      # while walking, the phone's place by its last stretch, held by the whole walk (last-stretch.mjs; the rule: docs/TWIN-TUNING.md 6.95). All with today's switches: no word on trial reaches it
    shift; TOG=""; KEEP=last-stretch; unset TUNE_NEW TUNE_OLD; for w in "$@"; do case "$w" in graph=*) GR="${w#*=}" ;; together=*) TOG="${w#*=}" ;; sure=yes) KEEP=last-sure ;; *) echo "bears why=last: not a word it knows: $w"; exit 1 ;; esac; done
    if [ -n "$TOG" ]; then [[ "$TOG" =~ ^[a-z0-9]{1,20}\+[a-z0-9]{1,20}$ ]] || { echo "together=<second lot's run>+<first lot's>"; exit 1; }; KS=(); for k in ${TOG//+/ }; do node scan/tools/tune-r2.mjs get got "$KEEP-$k.json" > /dev/null || { echo "VOID: nothing kept of $k"; exit 1; }; KS+=("got/$KEEP-$k.json"); done; node scan/tools/$KEEP.mjs --read "${KS[@]}"; exit; fi
    [[ -n "${ASKED:-}" && "$GR" =~ ^[a-z0-9]{1,20}$ ]] || { echo "walks: the lot's; why=last graph=<ln1 on the second lot, lv11 on the first>"; exit 1; }
    node scan/tools/$KEEP.mjs --selftest || exit 1
    for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; rm -rf got-raw "raw-$W/onref.json"; done
    bash scan/tools/tune-graph-in.sh "$GR" . || { echo "VOID: the graph $GR could not be had: nothing run."; exit 1; }
    # (a walk the graph has and the words did not name would be missing from the others' shape, and from the count. Read off the graph's own store, whether it kept its solve's numbers or not)
    rm -rf graph-got; HAS="$(node scan/tools/tune-r2.mjs get graph-got "graph-$GR.tar" > /dev/null && tar -tf "graph-got/graph-$GR.tar" | sed -nE 's#^.*graph-([0-9]+)\.json$#\1#p')" || true; rm -rf graph-got; [ -n "$HAS" ] || { echo "VOID: which walks the graph $GR has could not be read: nothing run."; exit 1; }
    for W in $HAS; do [[ ",$WALKS," == *",$W,"* ]] || { echo "VOID: the graph $GR has walk $W, which was not named: nothing run."; exit 1; }; done
    IN=(); for W in ${WALKS//,/ }; do if [ -s "raw-$W/onref.json" ]; then IN+=("raw-$W"); else echo "  $W: the graph $GR did not lay it: passed over."; fi; done; echo "=============================================================="
    node --max-old-space-size=6000 scan/tools/$KEEP.mjs "$KEEP-$RUN.json" "${IN[@]}" --on "$GR" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; node scan/tools/tune-r2.mjs put "$KEEP-$RUN.json"; exit
  fi
  if [ "${1:-}" = why=yes ]; then      # every stretch of every laid walk against every other walk (stretch-why.mjs): a reading for causes, in no rule
    shift; for w in "$@"; do case "$w" in graph=*) GR="${w#*=}" ;; placed=*) PL="${w#*=}" ;; way=with-bent|way=none-bent) WAY="${w#*=}" ;; ask=*) ASK="${w#*=}"; ASK="${ASK//+/,}" ;; *) echo "bears why=yes: not a word it knows: $w"; exit 1 ;; esac; done
    [[ -n "${ASKED:-}" && "$GR" =~ ^[a-z0-9]{1,20}$ && "$PL" =~ ^[a-z0-9]{0,20}$ && "$ASK" =~ ^[0-9,]*$ && ( ( -z "$PL" && -z "$WAY$ASK" ) || ( -n "$PL" && -n "$WAY" && -n "$ASK" ) ) ]] || { echo "walks: the lot's; why=yes graph=<lay run> [placed=<run of later> way=<with-bent | none-bent> ask=<walks>]"; exit 1; }
    [ -z "$PL" ] || { node scan/tools/tune-r2.mjs get got "later-$PL.tar" > /dev/null || { echo "VOID: later $PL kept nothing: nothing run."; exit 1; }; tar -xf "got/later-$PL.tar" --wildcards "later-work/plan-$WAY/*" || exit 1; rm -rf got; }
    node scan/tools/stretch-why.mjs --selftest || exit 1
    DS=(); for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - || exit 1; rm -rf got-raw "raw-$W/onref.json"; DS+=("raw-$W"); done
    # (graph=live: where the LIVE maps have each walk, the onref.json its last update kept with it)
    if [ "$GR" = live ]; then for W in ${WALKS//,/ }; do mkdir -p live-on; node scan/tools/twin-r2.mjs parts "$W" live-on onref.json > /dev/null 2>&1; [ ! -s live-on/onref.json ] || cp live-on/onref.json "raw-$W/"; rm -rf live-on; done
    else bash scan/tools/tune-graph-in.sh "$GR" . || { echo "VOID: the graph $GR could not be had: nothing run."; exit 1; }; fi
    IN=(); for D in "${DS[@]}"; do if [ -s "$D/onref.json" ]; then IN+=("$D"); else echo "  ${D#raw-}: the graph $GR did not lay it: passed over."; fi; done
    if [ -n "$PL" ]; then C=0; for W in ${ASK//,/ }; do [ -s "raw-$W/onref.json" ] && [ -s "later-work/plan-$WAY/$W/onref.json" ] || { echo "  $W: not laid by the graph, or no placing of it kept: passed over."; continue; }; node --max-old-space-size=6000 scan/tools/stretch-why.mjs --placed "later-work/plan-$WAY" "$W" "${IN[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || C=1; done; exit $C; fi
    node --max-old-space-size=6000 scan/tools/stretch-why.mjs "${IN[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  PL=""; GR=""; WAY=""; IN=""; ASK=""; FAR=""; TOLD=""; MIN=300; SELF=yes; TOG=""; T0=$(date +%s)
  for w in "$@"; do case "$w" in placed=*) PL="${w#*=}" ;; graph=*) GR="${w#*=}" ;; way=with-bent|way=none-bent) WAY="${w#*=}" ;; within=none) IN=none ;; ask=*) ASK="${w#*=}"; ASK="${ASK//+/,}" ;; strangers=*) FAR="${w#*=}"; FAR="${FAR//+/,}" ;; told=yes) TOLD=yes ;; minutes=*) MIN="${w#*=}" ;; selftest=no) SELF="" ;; selftest=long) SELF=long ;; together=*) TOG="${w#*=}" ;; *) echo "bears: not a word it knows: $w"; exit 1 ;; esac; done
  if [ -n "$TOG" ]; then [[ "$TOG" =~ ^[a-z0-9]{1,20}\+[a-z0-9]{1,20}$ ]] || { echo "together=<run>+<run>"; exit 1; }; KS=(); for k in ${TOG//+/ }; do node scan/tools/tune-r2.mjs get got "shape-witness-$k.json" > /dev/null || { echo "VOID: nothing kept of $k"; exit 1; }; KS+=("got/shape-witness-$k.json"); done; node scan/tools/shape-witness.mjs together "${KS[@]}"; exit; fi
  [[ -n "${ASKED:-}" && "$PL" =~ ^[a-z0-9]{1,20}$ && "$GR" =~ ^[a-z0-9]{1,20}$ && -n "$WAY" && "$MIN" =~ ^[0-9]{1,3}$ && "$ASK" =~ ^[0-9,]*$ && "$FAR" =~ ^[0-9,]*$ ]] || { echo "walks: the lot's; placed=<run of later> graph=<its control> way=<with-bent | none-bent> [within=none] ask=<walks> strangers=<walks> [told=yes]"; exit 1; }
  if [ -n "$TOLD" ]; then FAR=""; elif [ -z "$ASK" ] || [ -z "$FAR" ]; then echo "ask= and strangers= are wanted (or told=yes)"; exit 1; fi
  for W in ${FAR//,/ }; do [[ ",$WALKS," != *",$W,"* ]] || { echo "VOID: $W, named as another lot's, is among the lot's own: nothing run."; exit 1; }; done
  if [ -n "$SELF" ]; then node scan/test/shape-witness.test.js $([ "$SELF" != long ] || echo long) > self.txt 2>&1 || { tail -12 self.txt | cut -c1-300; echo "THE SELF-TEST FAILED: nothing run"; exit 1; }; grep -E "^  [0-9]+ s: |^shape-witness" self.txt | cut -c1-890; fi
  node scan/tools/tune-r2.mjs get got "later-$PL.tar" > /dev/null || { echo "VOID: later $PL kept nothing: nothing run."; exit 1; }; tar -xf "got/later-$PL.tar" --wildcards "later-work/plan-$WAY/*" ${IN:+"later-work/plan-$IN/*"} 2> /dev/null || { echo "VOID: later $PL holds no plan-$WAY${IN:+ or no plan-$IN}: nothing run."; exit 1; }; rm -rf got
  # (told=yes with no ask=: every walk that run gave a place; those the graph did not lay are passed over below, and named)
  ALL=""; [ -n "$ASK" ] || { ALL=yes; ASK=$(cd "later-work/plan-$WAY" && for W in [0-9]*; do [[ ",$WALKS," != *",$W,"* ]] || echo "$W"; done | paste -sd, -); }
  # (a walk that kept no trail stands under none-bent alone: photo_place.py names that way so)
  [ -z "$ALL" ] || for W in ${WALKS//,/ }; do [ -s "later-work/plan-$WAY/$W/onref.json" ] || echo "  $W: later $PL kept no placing of it in plan-$WAY: not asked."; done
  for W in ${ASK//,/ }; do [[ ",$WALKS," == *",$W,"* ]] || { echo "VOID: $W is not among the lot's walks: nothing run."; exit 1; }; for P in "$WAY" $IN; do [ -s "later-work/plan-$P/$W/onref.json" ] || { echo "VOID: later $PL kept no placing of $W in plan-$P: NOT TOLD, nothing run."; exit 1; }; done; done
  # the lot as the graph lays it: what a pack says of a walk's place is taken away first, so that a walk the graph did not lay vouches for nothing
  DS=(); for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - || exit 1; rm -rf got-raw "raw-$W/onref.json"; DS+=("raw-$W"); done
  bash scan/tools/tune-graph-in.sh "$GR" . || { echo "VOID: the graph $GR could not be had: nothing run."; exit 1; }
  # (a replay the graph did not lay is asked of the shape of all it did lay; but not where its own capture, or another replay of that, is among those: the same walk would vouch for itself)
  of_() { python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1])).get("replayOf") or "")' "raw-$1/meta.json" 2> /dev/null; }
  K=""; for W in ${ASK//,/ }; do R=""; SAME=""; [ -s "raw-$W/onref.json" ] || R=$(of_ "$W"); [ -z "$R" ] || for V in ${WALKS//,/ }; do if [ -s "raw-$V/onref.json" ] && { [ "$V" = "$R" ] || [ "$(of_ "$V")" = "$R" ]; }; then SAME="$V"; fi; done
    if [ -s "raw-$W/onref.json" ]; then K="$K,$W"; elif [ -n "$R" ] && [ -z "$SAME" ]; then K="$K,$W"; echo "  $W: a replay, which the graph $GR did not lay: asked of the shape of all it did lay."; elif [ -n "$ALL" ]; then echo "  $W: ${SAME:+the same walk as $SAME, a replay of it or of what it replays, and }the graph $GR did not lay it: not asked."; elif [ -n "$SAME" ]; then echo "VOID: $W is a replay, and the graph $GR laid $SAME, the same walk: it would vouch for itself: nothing run."; exit 1; else echo "VOID: the graph $GR did not lay $W: nothing run."; exit 1; fi; done; ASK="${K#,}"; [ -n "$ASK" ] || { echo "VOID: none to ask."; exit 1; }
  node --max-old-space-size=6000 scan/tools/reference-laid.mjs refs left-refs "${DS[@]}" 2>&1 | cut -c1-300; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  for W in ${ASK//,/ }; do [ -s "left-refs/ref-$W.bin" ] || { echo "VOID: no shape of the others for $W: nothing run."; exit 1; }; done
  if [ -n "$FAR" ]; then node --max-old-space-size=6000 scan/tools/shape-witness.mjs whole whole.bin "${DS[@]}" || exit 1; mkdir far
    for W in ${FAR//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && ls got-raw/raw-$W.tar.* > /dev/null 2>&1 || { echo "VOID: walk $W could not be had: nothing run."; exit 1; }; cat got-raw/raw-$W.tar.* | tar -xf - -C far || exit 1; rm -rf got-raw "far/raw-$W/onref.json"; done; fi
  # the asked walks one after another, each over all the cores (the same answer as by one: the self-test says so); then the strangers, one to a core; what is not done by minutes= says so and is no word
  mkdir units; UNTIL=$((T0 + 10#$MIN * 60)); MORE=(); [ -z "$IN" ] || MORE+=(--piece); [ -z "$TOLD" ] || MORE+=(--told); J=$(nproc); C=0
  for W in ${ASK//,/ }; do node --max-old-space-size=4000 scan/tools/shape-witness.mjs ask "units/$W.json" "left-refs/ref-$W.bin" "raw-$W" "later-work/plan-$WAY/$W/onref.json" ${IN:+--within "later-work/plan-$IN/$W/onref.json"} "${MORE[@]}" --until "$UNTIL" --cores "$J" 2>&1 | cut -c1-300; [ "${PIPESTATUS[0]}" = 0 ] || C=1; done
  if [ -n "$FAR" ]; then for W in ${FAR//,/ }; do echo stranger "units/far-$W.json" whole.bin "far/raw-$W" --until "$UNTIL"; done | xargs -P "$J" -L 1 node --max-old-space-size=3000 scan/tools/shape-witness.mjs 2>&1 | cut -c1-300; [ "${PIPESTATUS[1]}" = 0 ] || C=1; fi
  echo "=============================================================="
  node scan/tools/shape-witness.mjs read "shape-witness-$RUN.json" units "$ASK" "${FAR:--}" $([ -z "$TOLD" ] || echo told) --of "$PL on $GR, $WAY${IN:+ within $IN}"; R=$?
  node scan/tools/tune-r2.mjs put "shape-witness-$RUN.json" || exit 1; [ "$C" = 0 ] || { echo "VOID: an asking failed (above)."; exit 1; }; exit "$R"
fi
if [ "$WHAT" = plans ]; then
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; T=""; NEWS=""; SPOIL=""; OTHER=""; LEFT=""; for w in "$@"; do case "$w" in leftout=*) LEFT="${w#*=}" ;; ties=*) T="${w#*=}" ;; new=*) NEWS="${w#*=}" ;; spoil=yes) SPOIL=yes ;; other=*) OTHER="${w#*=}" ;; esac; done; [[ "$T" =~ ^[a-z0-9]{1,20}$ ]] || { echo "ties=<run>"; exit 1; }
  GR=""; FR=""; LV=""; BEY=""; for w in "$@"; do case "$w" in beyond=*) BEY="${w#*=}" ;; graph=*) GR="${w#*=}" ;; from=*) FR="${w#*=}" ;; live=yes) LV=yes ;; esac; done
  if [ -n "$GR" ]; then      # (live=yes: and against where the LIVE map has each walk, the onref.json its last update kept with it) graph=<lay run> from=<the plans run it started from>: nothing placed again, the laying's whole result against its start by the ties (which it moved, which it left)
    [[ "$GR" =~ ^[a-z0-9]{1,20}(\+[a-z0-9]{1,20}){0,3}$ && "$FR" =~ ^[a-z0-9]{0,20}$ && -n "$FR$LV" ]] || { echo "graph=<lay run>[+<lay run>] from=<plans run>, or live=yes without it"; exit 1; }
    node scan/tools/tune-r2.mjs get got "ties-$T.npz" > /dev/null || exit 1; IDS=(); P=was/plan-sized; if [ -n "$FR" ]; then node scan/tools/tune-r2.mjs get got "plans-$FR.tar" > /dev/null || exit 1; mkdir was; tar -xf "got/plans-$FR.tar" -C was; [ -d was/plan-new ] && P=was/plan-new; fi
    for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf - --wildcards '*/track-*' '*/live.json' 2> /dev/null; rm -rf got-raw; IDS+=("$W"); mkdir -p "plan-start/$W"; [ -n "$FR" ] && cp "$P/$W/onref.json" "plan-start/$W/" 2> /dev/null
      if [ -n "$LV" ]; then mkdir -p "plan-live/$W"; node scan/tools/twin-r2.mjs parts "$W" "plan-live/$W" onref.json > /dev/null 2>&1; [ -s "plan-live/$W/onref.json" ] || rm -f "plan-live/$W/onref.json"; fi; done
    if [ -n "$BEY" ]; then [[ "$BEY" =~ ^[a-z0-9]{1,20}$ ]] || exit 1; node scan/tools/tune-r2.mjs get got "graph-$BEY.tar" > /dev/null && tar -xOf "got/graph-$BEY.tar" graph/ties.npz > beyond.npz && [ -s beyond.npz ] || { echo "beyond=$BEY: that laying kept no ties"; exit 1; }
      echo "(THE LAYING below, where it is said what ties it had, is $BEY: every tie that one was given, near which a kept-back tie proves nothing new)"; fi
    FAR=(); for G in ${GR//+/ }; do rm -rf graph plan-laid; node scan/tools/tune-r2.mjs get got "graph-$G.tar" > /dev/null || exit 1; tar -xf "got/graph-$G.tar"; TI="got/ties-$T.npz"
      echo "=============================================================="; [ "$G" = "$GR" ] || echo "== $G"; if [ -f graph/back.npz ]; then TI=graph/back.npz; echo "(judged by the ties this laying never knew of)"; fi
      for W in "${IDS[@]}"; do mkdir -p "plan-laid/$W"; cp "graph/graph-$W.json" "plan-laid/$W/onref.json" 2> /dev/null; if [ -n "$LV" ] && [ -f "graph/start-$W.json" ]; then cp "graph/start-$W.json" "plan-live/$W/onref.json"; fi; done      # (a run of start=live keeps the live map it began from: a map update may have gone by since)
      [ -n "$FR" ] && python -I scan/tools/tie_plans.py "$TI" . "start,laid" "${IDS[@]}" 2>&1 | grep -v "how far laid" | cut -c1-600
      python -I scan/tools/tie_plans.py became graph "${IDS[@]}" 2>&1 | cut -c1-600; HAD=(); [ -f graph/ties.npz ] && [ -f graph/back.npz ] && HAD=(--had graph/ties.npz); [ -n "$BEY" ] && HAD=(--had beyond.npz)
      if [ -n "$LV" ]; then echo "AGAINST THE LIVE MAP (where its last update has each walk; $(ls plan-live/*/onref.json | grep -c .) of ${#IDS[@]} kept):"; python -I scan/tools/tie_plans.py "$TI" . "live,laid" "${IDS[@]}" --keep "far-$G.npz" "${HAD[@]}" 2>&1 | grep -v "how far laid" | cut -c1-600; FAR+=("far-$G.npz"); fi; done
    if [ ${#FAR[@]} -gt 1 ]; then echo "=============================================================="; python -I scan/tools/tie_plans.py pool "${FAR[@]}" 2>&1 | cut -c1-600; fi; exit 0
  fi
  node scan/tools/tune-r2.mjs get got "ties-$T.npz" > /dev/null || exit 1; mkdir -p plan-now plan-sized; IDS=(); TWO=sized; REF=""; [ -n "$NEWS" ] && TWO=new; TRAIL=""; [[ "+$NEWS+" == *+bytrail+* ]] && TRAIL=yes
  if [ -n "$OTHER" ]; then node scan/tools/twin-r2.mjs parts "$OTHER" other-lot meta.json > /dev/null; node --input-type=module -e 'import { readFileSync, writeFileSync } from "node:fs"; import { BUCKET, readObject } from "./scan/tools/twin-r2.mjs"; const b = await readObject(BUCKET, `refs/${JSON.parse(readFileSync("other-lot/meta.json", "utf8")).map}.bin`); if (!b) process.exit(1); writeFileSync("other-lot.bin", b);' 2> /dev/null || { echo "the other lot has no reference"; exit 1; }; REF=other-lot.bin; fi
  if [ -n "$LEFT" ]; then DS=()      # leftout=<graph run>: each walk placed on a reference of the OTHERS alone, where that run lays them (the map's own reference holds the walk itself)
    for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; DS+=("raw-$W"); done
    bash scan/tools/tune-graph-in.sh "$LEFT" . || exit 1; node --max-old-space-size=6000 scan/tools/reference-laid.mjs refs left-refs "${DS[@]}" 2>&1 | cut -c1-300; rm -rf "${DS[@]}"; fi
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; IDS+=("$W")
    if [ -n "$NEWS" ]; then cp "raw-$W/live.json" live-was.json; fi
    for P in now "$TWO"; do rm -f "raw-$W/onref.json"; echo "$W, $P:"
      # (new=bytrail: the corners' own plan is made first, beside it; then the folder is made blind and the walk starts from its trail)
      if [ $P = new ] && [ -n "$TRAIL" ]; then python -I scan/tools/trail_start.py blind "raw-$W" || exit 1; python -I scan/tools/trail_start.py start plan-new trail-frame.json "raw-$W" 2>&1 | grep -v "^STARTED" | cut -c1-890; [[ "${PIPESTATUS[0]}" = [03] ]] || exit 1; python -I scan/tools/trail_start.py check "raw-$W" || exit 1; continue; fi
      ON=(); SZ=$([ $P = sized ] && echo yes || echo no); TN=""; if [ -n "$NEWS" ]; then SZ=yes; [ $P = new ] && TN="${NEWS//+/ }"; fi
      if [ $P = new ] && [ -n "$REF" ]; then ON=("$REF"); fi; if [ -n "$LEFT" ]; then [ -f "left-refs/ref-$W.bin" ] || { echo "  no reference of the others: passed over"; continue; }; ON=("left-refs/ref-$W.bin"); fi
      if [ $P = new ] && [ -n "$SPOIL" ]; then node -e 'const f = require("fs"), p = process.argv[1], L = JSON.parse(f.readFileSync(p)), by = new Map(); for (const m of L.marks || []) if (m.map) { if (!by.has(m.id)) by.set(m.id, by.size); const a = 2.4 * by.get(m.id) + 0.7; m.map = [m.map[0] + 3.05 * Math.cos(a), m.map[1] + 3.05 * Math.sin(a)]; } f.writeFileSync(p, JSON.stringify(L)); console.log(`  (${by.size} corners each moved 10 ft)`);' "raw-$W/live.json"; fi
      PLAN_NOW="plan-now/$W/onref.json" PLAN_SIZED=$SZ TUNE_NEW="$TN" node scan/tools/twin-onref.mjs --plan "raw-$W" "${ON[@]}" 2>&1 | cut -c1-330; mkdir -p "plan-$P/$W"; [ -f "raw-$W/onref.json" ] && cp "raw-$W/onref.json" "plan-$P/$W/onref.json"; done
    if [ -n "$NEWS" ]; then mv live-was.json "raw-$W/live.json"; fi
  done
  echo "=============================================================="
  if [ -n "$TRAIL" ]; then JD=(); for W in "${IDS[@]}"; do [ -f "plan-new/$W/onref.json" ] && JD+=("$W"); done; python -I scan/tools/tie_plans.py "got/ties-$T.npz" . "now,new" "${JD[@]}" 2>&1 | grep -v "how far new" | cut -c1-600; python -I scan/tools/trail_start.py judge . now new "${IDS[@]}" 2>&1 | cut -c1-890      # (two frames: how far one lies from the other means nothing before one move is taken out)
  else python -I scan/tools/tie_plans.py "got/ties-$T.npz" . "now,$TWO" "${IDS[@]}" 2>&1 | cut -c1-600; fi
  tar -cf "plans-$RUN.tar" plan-now "plan-$TWO"; node scan/tools/tune-r2.mjs put "plans-$RUN.tar"; exit 0
fi
if [ "$WHAT" = lay ]; then     # the very step of the map's update (lay-walks.sh) on the packed walks, nothing kept with them; its placing kept as graph-<run>.tar
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; DS=(); FROM=""; TINY=""; ANEW=""; BEGIN=""; WAS=""; WIDE=""; TRAIL=""; for w in "$@"; do [[ "$w" == new=* && "+${w#new=}+" == *+bytrail+* ]] && TRAIL=yes; done; TA=(); IDS=(); SECOND=""; for w in "$@"; do [[ "$w" == new=* && "+${w#new=}+" == *+secondlook+* ]] && SECOND=yes; done
  for w in "$@"; do case "$w" in keepback=[0-3]) export KEEP_BACK="${w#*=}" ;; new=*) export TUNE_NEW="${w#*=}"; TUNE_NEW="${TUNE_NEW//+/ }" ;; plans=*) FROM="${w#*=}"; node scan/tools/tune-r2.mjs get got "plans-$FROM.tar" > /dev/null || exit 1; tar -xf "got/plans-$FROM.tar" ;; was=*) WAS="${w#*=}" ;; lose=*) LOSE="${w#*=}" ;; wide=*) WIDE="${w#*=}" ;; start=live) BEGIN=live ;; start=*) echo "start=live"; exit 1 ;; mend=newhush) ANEW=yes ;; mend=*) echo "lay: mend=newhush"; exit 1 ;; small=*) TINY="${w#*=}"; [[ "$TINY" =~ ^[0-9]{13}([+][0-9]{13})*$ ]] || { echo "small=<replay>[+<replay>]"; exit 1; } ;; esac; done      # (each walk starting where that run's plan-sized has it)
  # (xfeat is the bench's alone, task later, until it is judged: a laying under its name would be SIFT's, and be read as the matcher's)
  if [[ " ${TUNE_NEW:-} " =~ [,\ ]xfeat[,\ ] ]]; then echo "lay: the laying does not know the word xfeat yet (task later alone does): it would run with SIFT alone under that name: nothing run"; exit 1; fi
  if [[ " ${TUNE_NEW:-} " =~ [,\ ]shape[,\ ] ]]; then echo "lay: the laying does not know the word shape (task later alone does, docs/TWIN-TUNING.md 6.91): a walk no trail bears out would be refused under that name as ever: nothing run"; exit 1; fi
  if [ -n "${LOSE:-}" ]; then [[ ",$WALKS," == *",$LOSE,"* && "$BEGIN" = live && "$WAS" =~ ^[a-z0-9]{1,20}$ ]] || { echo "lose=<one of the walks> goes with start=live and was=<the same laying without it>"; exit 1; }
    node scan/tools/tune-r2.mjs get got-was "graph-$WAS.tar" > /dev/null || { echo "VOID: $WAS kept no graph: nothing to set this beside, nothing run."; exit 1; }; tar -xf "got-was/graph-$WAS.tar" -C got-was; fi
  if [ -n "$BEGIN" ] && [ -n "$TRAIL$FROM" ]; then echo "start=live is a start of its own: no plans=, no new=bytrail"; exit 1; fi
  if [ -n "$SECOND" ] && [ -z "$TRAIL" ]; then echo "secondlook goes with bytrail: new=bytrail+secondlook"; exit 1; fi
  if [ -n "$TRAIL" ]; then [ -z "$FROM" ] || { echo "new=bytrail starts from the trails: no plans="; exit 1; }; [[ "$WAS" =~ ^[a-z0-9]{0,20}$ && "$WIDE" =~ ^[a-z0-9]{0,20}$ ]] || { echo "was=<graph run> wide=<an earlier run of this>"; exit 1; }
    # (THE CONTROL: which ties it was kept back, and of them the photos and their places in the walks' own sessions alone. Its placings go from this machine again until all is laid)
    if [ -n "$WAS" ]; then node scan/tools/tune-r2.mjs get got-was "graph-$WAS.tar" > /dev/null || { echo "VOID: the control $WAS stood down or was never made (it kept no graph): nothing to judge by, nothing run."; exit 1; }
      if [ -n "${KEEP_BACK:-}" ] && tar -xOf "got-was/graph-$WAS.tar" graph/back.npz > was-back.npz 2> /dev/null; then export TRAIL_LIKE="$PWD/was-back.npz"; else rm -f was-back.npz; [ -z "${KEEP_BACK:-}" ] || echo "(the control $WAS was kept nothing back: it saw the ties it is judged by below)"; fi; rm -rf got-was; fi
    if [ -n "$WIDE" ]; then node scan/tools/tune-r2.mjs get got-first "trail-$WIDE.tar" > /dev/null || { echo "no trail-$WIDE kept"; exit 1; }; mkdir first; tar -xf "got-first/trail-$WIDE.tar" -C first; rm -rf got-first; [ -f first/wide.npz ] || { echo "trail-$WIDE holds no ties"; exit 1; }
      # (its ties were let through or thrown out by the word it had: they serve a run with the same word alone)
      if [ -n "$SECOND" ] && [ ! -f first/second.npz ]; then echo "trail-$WIDE was made without secondlook: its ties do not serve"; exit 1; fi; if [ -z "$SECOND" ] && [ -f first/second.npz ]; then echo "trail-$WIDE was made with secondlook: its ties do not serve"; exit 1; fi; fi
    python -I scan/tools/trail_start.py --selftest > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing laid"; exit 1; }; cut -c1-890 self.txt
    if [ -n "$SECOND" ]; then python -I scan/tools/second_look.py --selftest > self.txt 2>&1 || { tail -3 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing laid"; exit 1; }; cut -c1-890 self.txt; fi; fi
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*' '*/grids-mended.json' 2> /dev/null || true; rm -rf pack
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw
    if [ -n "$FROM" ]; then rm -f "raw-$W/onref.json"; P=plan-sized; [ -d plan-new ] && P=plan-new; [ -f "$P/$W/onref.json" ] && cp "$P/$W/onref.json" "raw-$W/onref.json"; fi
    # (start=live: as the last update left it. One an earlier night laid is put where lay-walks.sh finds an earlier night's file, and goes the update's own road from there: laid.txt, the one height, its start)
    if [ -n "$BEGIN" ]; then rm -f "raw-$W/onref.json"; mkdir -p "live-$W" "m1-lay/was-$W"; SAID="$(node scan/tools/twin-r2.mjs parts "$W" "live-$W" onref.json 2>&1)"
      # (no such file: the map never placed that walk. Anything else that left us without one is a store that did not answer, and a laying without the walk would be judged by other ties than its control's)
      if [ -f "live-$W/refused.txt" ] || { [ ! -s "live-$W/onref.json" ] && [[ "$SAID" != *"none of the parts asked for is there"* ]]; }; then echo "$W: where the live map has it could not be read: nothing run"; exit 1; fi
      if [ -s "live-$W/onref.json" ]; then cp "live-$W/onref.json" "raw-$W/onref.json"; if grep -q '"by":"the walks together"' "live-$W/onref.json"; then cp "live-$W/onref.json" "m1-lay/was-$W/onref-laid.json"; fi; else echo "  $W: the live map kept no place of it: left out"; fi; fi
    if [ -n "$TRAIL" ]; then python -I scan/tools/trail_start.py blind "raw-$W" || exit 1; if node scan/tools/tune-r2.mjs get got "mend-$W.tar" > /dev/null; then tar -xf "got/mend-$W.tar"; rm -rf got; fi; fi
    if [[ "+$TINY+" == *"+$W+"* ]]; then       # (small=: a replay, in no pack: its pictures as `names` made them small, and none of its full ones; docs/TWIN-TUNING.md 6.92 (2) 5)
      node scan/tools/tune-r2.mjs get got-small "small-$W.tar" > /dev/null && [ -s "got-small/small-$W.tar" ] || { echo "VOID: $W has no small pictures yet (task names): nothing run."; exit 1; }; tar -xf "got-small/small-$W.tar" -C pics; rm -rf got-small "raw-$W"/key-*.jpg; mv "pics/small-$W"/* "raw-$W/"; echo "  $W: a replay, its small pictures"; fi
    [ -d "pics/m1-$W" ] && mv "pics/m1-$W"/* "raw-$W/"; rm -f "raw-$W"/weak-* "raw-$W"/weaklabels-*; mv "raw-$W" "m1-$W"; DS+=("m1-$W")
    # (A PACK KEPT SINCE THE WALKS ARE LAID TOGETHER holds the grids put right already, and tune_lag.py rightly will not do them twice: cu1, 2026-12-31, had no depth at all, 0 of 58,649 pairs. What the update itself found from the
    # page's own, kept with the walk under the names lay-walks.sh looks for, serves. Not there: said, and nothing run, for a laying without depth would be read as one that stood down)
    # (mend=newhush: the grids as the mender has them now (task lag new=yes), those unlike every moment empty: docs/TWIN-TUNING.md 6.117 (12))
    if [ -n "$ANEW" ] && node scan/tools/tune-r2.mjs get got-none "mend2-$W.tar" > /dev/null && [ "$(tar -xOf "got-none/mend2-$W.tar" "mend2-$W/ways.json" 2> /dev/null)" = "{}" ]; then rm -rf got-none; echo "  $W: it holds nothing to put back"
    elif [ -n "$ANEW" ]; then rm -rf got-none; LG="$(sed -n 's/^export LAG=\([^ ]*\) MENDED=\(.*\)$/\1 \2/p' scan/tools/lay-walks.sh)"; mkdir -p "m1-lay/k-$W"; node scan/tools/tune-r2.mjs get got-anew "lag2-$W.npz" "mend2-$W.tar" > /dev/null && tar -xf "got-anew/mend2-$W.tar" -C got-anew && python -I scan/tools/tune_lag.py --hush "got-anew/mend2-$W" || { echo "VOID: $W: no depth put back anew (task lag new=yes first): nothing run."; exit 1; }
      mv "got-anew/mend2-$W" "got-anew/mend-$W"; mv "got-anew/lag2-$W.npz" "m1-lay/k-$W/${LG% *}"; tar -cf "m1-lay/k-$W/${LG#* }" -C got-anew "mend-$W"; rm -rf got-anew "m1-$W/grids-mended.json"; echo "  $W: its depth's own frames as the mender finds them now"; fi
    if [ -f "m1-$W/grids-mended.json" ]; then LG="$(sed -n 's/^export LAG=\([^ ]*\) MENDED=\(.*\)$/\1 \2/p' scan/tools/lay-walks.sh)"; mkdir -p "m1-lay/k-$W"; node scan/tools/twin-r2.mjs parts "$W" "m1-lay/k-$W" $LG > /dev/null 2>&1
      for F in $LG; do [ -s "m1-lay/k-$W/$F" ] || { echo "VOID: $W: the pack's grids are put right already and the update kept no $F with it: nothing run."; exit 1; }; done; rm -f "m1-$W/grids-mended.json"; echo "  $W: its depth's own frames as the update found them"; fi
  done; rm -rf pics
  # (lose=: THE UPDATE'S OWN CASE, 6.75 bar 5: on this machine that walk has no place, no laid file and no corner, as one walked past the corners has. Its pictures and its trail stay)
  if [ -n "${LOSE:-}" ]; then python -I scan/tools/trail_start.py blind "m1-$LOSE" || exit 1; rm -f "m1-lay/was-$LOSE/onref-laid.json"; echo "$LOSE: its place and its corners taken away."; fi
  echo "=============================================================="
  if [ -n "$TRAIL" ]; then      # every walk where the photos' vote puts it from its trail (or refused, with no onref.json: lay-walks.sh passes it over); of the laid result nothing is on this machine yet
    for D in "${DS[@]}"; do W="${D#m1-}"; ln -sfn "$D" "raw-$W"; IDS+=("$W"); G="mend-$W"; [ -d "$G" ] || G="-"; TA+=(--walk "raw-$W" "raw-$W" "$G"); done
    python -I scan/tools/trail_start.py check "${DS[@]}" || exit 1; python -I scan/tools/trail_start.py start plan-trail trail-frame.json "${DS[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "NO WALK COULD BE STARTED: nothing laid"; exit 1; }
    if [ -n "$WIDE" ]; then diff -rq first/plan-trail plan-trail > /dev/null || { echo "$WIDE started these walks elsewhere, or other walks: its ties do not serve"; exit 1; }; cp first/wide.npz .; [ -z "$SECOND" ] || { cp first/second.npz .; cp first/second.txt . 2> /dev/null && { echo "HOW THE SECOND LOOK OF $WIDE WENT, whose ties serve here too (its check is this run's check):"; cat second.txt; } }; echo "THE FAR TIES OF $WIDE, from these very starts, serve again."
    else timeout 100m python -I scan/tools/photo_ties.py wide.npz "${TA[@]}" --wide 1 --near 10 --far 10 --facing 40 --each 40 --most 300000 ${SECOND:+--far 99 --twist 180 --thing 0} 2>&1 | cut -c1-890; fi; [ -f wide.npz ] || exit 1; TIES="wide.npz"      # (secondlook: a trail 30 ft or 15 degrees wrong threw out the very ties that say so; the vote has its own bars)
    if [ -n "$SECOND" ]; then [ -f second.npz ] || timeout 90m python -I scan/tools/second_look.py look second.npz plan-trail wide.npz "${TA[@]}" 2>&1 | cut -c1-890 | tee second.txt; [ -f second.npz ] || { echo "VOID: THE SECOND LOOK DID NOT FINISH: nothing laid"; exit 1; }; TIES="wide.npz,second.npz"; fi; for W in "${IDS[@]}"; do rm -rf "mend-$W"; done      # (lay-walks.sh makes its own)
    python -I scan/tools/trail_start.py place plan-placed plan-trail "$TIES" "${DS[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "THE VOTE DID NOT FINISH: nothing laid"; exit 1; }; python -I scan/tools/trail_start.py check --placed "${DS[@]}" || exit 1
    [ -z "$SECOND" ] || { rm -rf plan-first; cp -r plan-placed plan-first; }      # (secondlook: what is counted as placed is counted here, and a walk refused once the control's spots are out would never be judged)
    export TRAIL_TIES="$PWD/${TIES//,/,$PWD/}" TRAIL_STARTS="$PWD/plan-trail" TRAIL_PLACED="$PWD/plan-placed"
  fi
  LAY_DRY=1 bash scan/tools/lay-walks.sh m1-lay "${DS[@]}"
  [ -z "${LOSE:-}" ] || python -I scan/tools/photo_place.py beside got-was/graph "$LOSE" "${DS[@]}" 2>&1 | cut -c1-890
  if [ -n "$TRAIL" ]; then      # judged whether the laying believed itself or stood down (then `laid` is where the vote put them)
    [ ! -f m1-lay/not-kept-back ] || exit 1; python -I scan/tools/trail_start.py check --placed "${DS[@]}" || exit 1; mkdir -p plan-laid plan-was
    JD=(); for W in "${IDS[@]}"; do if [ -f "plan-trail/$W/onref.json" ] || { [ -n "$SECOND" ] && [ -f "plan-placed/$W/onref.json" ]; }; then JD+=("$W"); fi; done      # (a walk whose track cannot be read has nothing to be judged by)
    for W in "${IDS[@]}"; do [ -f "m1-$W/onref.json" ] && mkdir -p "plan-laid/$W" && cp "m1-$W/onref.json" "plan-laid/$W/"; done; tar -cf "trail-$RUN.tar" plan-trail plan-placed plan-laid ${SECOND:+plan-first second.txt} ${TIES//,/ }; node scan/tools/tune-r2.mjs put "trail-$RUN.tar"
    [ -s m1-lay/laid.txt ] && echo "LAID WITH NO CORNER: $(grep -c . m1-lay/laid.txt) of ${#IDS[@]} walks by the usual laying." || echo "LAID WITH NO CORNER: none; the usual laying stood down, and laid below is where the vote put them."
    if [ -n "$WAS" ] && node scan/tools/tune-r2.mjs get got-was "graph-$WAS.tar" > /dev/null; then tar -xf "got-was/graph-$WAS.tar" -C got-was; for W in "${IDS[@]}"; do [ -f "got-was/graph/graph-$W.json" ] && mkdir -p "plan-was/$W" && cp "got-was/graph/graph-$W.json" "plan-was/$W/onref.json"; done
      python -I scan/tools/trail_start.py judge ${SECOND:+--by-stretch} . was "trail,${SECOND:+first,}placed,laid" "${IDS[@]}" 2>&1 | cut -c1-890; fi
    if [ -f m1-lay/back.npz ]; then echo "BY THIS RUN'S OWN TIES KEPT BACK (nothing above was given them$([ -n "${TRAIL_LIKE:-}" ] || echo "; the control saw most of them")):"; for N in placed,laid was,laid; do [ $N = was,laid ] && [ -z "$(ls plan-was)" ] && continue; python -I scan/tools/tie_plans.py m1-lay/back.npz . $N "${JD[@]}" 2>&1 | grep -v "how far laid" | cut -c1-600; done; fi
    if [ -f was-back.npz ] && [ -n "$(ls plan-was)" ]; then EARLY=-; [ -f first/kept.npz ] && EARLY=first/kept.npz
      python -I scan/tools/trail_start.py kept kept.npz was-back.npz . was,laid "$EARLY" "${JD[@]}" 2>&1 | cut -c1-890; [ -f kept.npz ] && { tar -rf "trail-$RUN.tar" kept.npz; node scan/tools/tune-r2.mjs put "trail-$RUN.tar"; }; fi
  fi
  [ -s m1-lay/laid.txt ] || [ -n "$BEGIN" ] || { echo "It stood down: nothing kept."; exit 0; }
  # (A SOLVE THAT DIED IS NOT ONE THAT STOOD DOWN, 2026-12-25: with both made to die the bench kept the live map as this run's own, and "not farther than live" passed with nothing solved)
  if [ -n "$BEGIN" ]; then for N in stiff loose; do [ -s "m1-lay/graph-$N/graph.json" ] || { echo "VOID: the $N solve did not finish (or the laying stopped before it: too few ties). Nothing is told by this run and nothing of it is kept: run it again."; exit 1; }; done; fi
  if [ -n "$BEGIN" ] && [ ! -f m1-lay/graph/graph.json ]; then echo "It stood down: the walks are kept where the live map has them, to count the ties by."; mkdir -p m1-lay/graph
    node -e 'const fs = require("fs"), r = (n) => JSON.parse(fs.readFileSync(`m1-lay/graph-${n}/graph.json`, "utf8")), s = r("stiff"), l = r("loose"); fs.writeFileSync("m1-lay/graph/graph.json", JSON.stringify({ ...l, believe: false, stood_down: { stiff: s.why ?? null, loose: l.why ?? null } }))' || exit 1; fi
  rm -rf graph; mkdir graph; for D in "${DS[@]}"; do [ -n "$TRAIL$BEGIN" ] && [ ! -f "$D/onref.json" ] && continue; cp "$D/onref.json" "graph/graph-${D#m1-}.json"; [ -n "$BEGIN" ] && cp "live-${D#m1-}/onref.json" "graph/start-${D#m1-}.json"; done; cp m1-lay/graph/graph.json graph/; [ -f m1-lay/back.npz ] && cp m1-lay/back.npz graph/; [ -n "$BEGIN" ] && cp m1-lay/ties.npz graph/; tar -cf "graph-$RUN.tar" graph; node scan/tools/tune-r2.mjs put "graph-$RUN.tar"; exit 0
fi
if [ "$WHAT" = sky ]; then     # where the walks' photos see straight through to the sky (sky_open.py), judged by the twin's evidence of an earlier score run
  GRAPH=""; EV=""; KN=(); for w in "$@"; do case "$w" in graph=*) GRAPH="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; selftest=yes) python -I scan/tools/sky_open.py --selftest 2>&1 | cut -c1-890 || exit 1 ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; esac; done
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$EV" =~ ^[a-z0-9]{1,20}$ ]] || { echo "graph=<run> evidence=<score run>"; exit 1; }
  node scan/tools/tune-r2.mjs get ev "evidence-$EV.tar" > /dev/null && tar -xf "ev/evidence-$EV.tar" && rm -rf ev || exit 1
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
  for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$W"; [ -d "$P" ] || P="raw-$W"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"; ARGS+=(--walk "raw-$W" "$P"); done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1
  echo "=============================================================="
  python -I scan/tools/sky_open.py make "sky-$RUN.npz" grid "${ARGS[@]}" "${KN[@]}" 2>&1 | cut -c1-890; [ -f "sky-$RUN.npz" ] || exit 1
  node scan/tools/tune-r2.mjs put "sky-$RUN.npz"
  python -I scan/tools/sky_open.py judge "sky-$RUN.npz" evidence grid 2>&1 | cut -c1-890; exit 0
fi
if [ "$WHAT" = hull ]; then      # is something there where no photo ever sees clear sky (tune_hull.py): sky=<sky run> evidence=<score run>
  SK=""; EV=""; for w in "$@"; do case "$w" in sky=*) SK="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; esac; done; [[ "$SK" =~ ^[a-z0-9]{1,20}$ && "$EV" =~ ^[a-z0-9]{1,20}$ ]] || { echo "sky=<sky run> evidence=<score run>"; exit 1; }
  node scan/tools/tune-r2.mjs get got "evidence-$EV.tar" "sky-$SK.npz" && tar -xf "got/evidence-$EV.tar" || exit 1
  python -I scan/tools/tune_hull.py "got/sky-$SK.npz" evidence grid 2>&1 | cut -c1-890; exit 0
fi
if [ "$WHAT" = skycells ]; then   # the twin's own frames' looks at the sky asked of the grid's cells (tune_sky_modal.py cells): high=<skyframes run> evidence=<score run> tie=<run>, and its knobs
  HIGH=""; EV=""; KN=(); for w in "$@"; do case "$w" in high=*) HIGH="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; esac; done
  [[ "$HIGH" =~ ^[a-z0-9]{1,20}$ && "$EV" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ ]] || { echo "high=<skyframes run> evidence=<score run> tie=<run>"; exit 1; }
  node scan/tools/tune-r2.mjs get got "evidence-$EV.tar" "skyframes-$HIGH.npz" "$TIE-twin-map.json" && tar -xf "got/evidence-$EV.tar" || exit 1
  python -I scan/tools/tune_sky_modal.py cells "got/skyframes-$HIGH.npz" grid "got/$TIE-twin-map.json" evidence skyhigh "${KN[@]}" 2>&1 | cut -c1-890; [ -f skyhigh/sky-twin.u8 ] || exit 1
  tar -cf "skyhigh-$RUN.tar" skyhigh; node scan/tools/tune-r2.mjs put "skyhigh-$RUN.tar"; exit 0
fi
if [ "$WHAT" = gap ]; then        # the light through the bare trees, the made maps' against the pictures' (tune_gap.py)
  SK=""; EV=""; GRAPH=""; KN=(); MAPS=(); TUNE=(); AS=(); LAID=(); THIN=(); CROSS=(); CARRY=(); SLIDE=""; WHO=""; ROOF=""; WALLS=""; TOPS=""; BESIDE=""; ONROOF=""; FAR=(); declare -A FROM=() SETS=() OF=(); for w in "$@"; do case "$w" in made=*) MADE="${w#*=}" ;; sky=*) SK="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; lockbox=yes) KN+=(--lockbox) ;; lockbox=only) KN+=(--lockbox-only) ;; selftest=yes) SELF=yes ;; dense=yes) DENSE=yes ;; as=*) AS+=("${w#*=}") ;; base=*) BASE="${w#*=}" ;; photos=*) READ="${w#*=}" ;; lay=*) LAID+=("${w#*=}") ;; thin=*) THIN+=("${w#*=}") ;; cross=*) CROSS+=("${w#*=}") ;; carry=*) CARRY+=("${w#*=}") ;; slide=*) SLIDE="${w#*=}" ;; who=*) WHO="${w#*=}" ;; roof=*) ROOF="${w#*=}" ;; walls=*) WALLS="${w#*=}" ;; tops=*) TOPS="${w#*=}" ;; beside=*) BESIDE="${w#*=}" ;; roofs=out) ONROOF=yes ;; far=1) FAR=(--far 1) ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; *) echo "not a word this knows: $w"; exit 1 ;; esac; done
  # (dense=yes: how dense the walks' own plant is, bare, of the first map, by the twin's frames and by the walks' photos, and no comparing of maps; with no sky=, on a lot with no twin, by the photos alone)
  [ -z "$SK" ] && [ -n "$GRAPH${READ:-}" ] && { ALONE=yes; SK=none; EV=none; TIE=none; }
  TIE="${TIE:-$CLEAN}"; [[ "$MADE" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20})*$ && "$SK" =~ ^[a-z0-9]{1,20}$ && "$EV" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{0,20}$ ]] || { echo "made=<map>+<map>.. sky=<skyframes run> tie=<run> evidence=<score run> [graph=<run>]"; exit 1; }
  if [ -n "$SELF" ]; then python -I scan/tools/tune_gap.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; fi
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
  if [ -n "${ALONE:-}" ]; then node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; node scan/tools/tune-score.mjs grid grid raw 2>&1 | cut -c1-890; [ -f grid/grid.json ] || exit 1
  else node scan/tools/tune-r2.mjs get got "evidence-$EV.tar" "skyframes-$SK.npz" "$TIE-twin-map.json" && tar -xf "got/evidence-$EV.tar" || exit 1; rm -f "got/evidence-$EV.tar"; fi
  for N in ${MADE//+/ }; do
    if [ "$N" = now ]; then P=grid/grid-plants.json; else node scan/tools/tune-r2.mjs get got "maps-$N.tar" > /dev/null && tar -xf "got/maps-$N.tar" || { echo "not made yet: $N"; exit 1; }; rm -f "got/maps-$N.tar"; P="maps-$N"; fi
    echo "== $N"; node scan/tools/tune-score.mjs light grid "$P" "light-$N" 2>&1 | cut -c1-890; [ -f "light-$N/light.json" ] || exit 1; MAPS+=(--map "$N" "light-$N"); FROM[$N]="$P"
  done
  # (as=<new name>:<map>:<NAME>=<number>[,..]: that map once more with some of the fusing's numbers changed, set beside the rest)
  for Q in "${AS[@]}"; do
    IFS=: read -r N M V <<< "$Q"; [[ "$N" =~ ^[a-z0-9]{1,20}$ && "$M" =~ ^[a-z0-9]{1,20}$ && "$V" =~ ^[a-zA-Z0-9_=.,]+$ ]] || { echo "as=<new name>:<map>:<NAME>=<number>"; exit 1; }
    P="maps-$M"; [ "$M" = now ] && P=grid/grid-plants.json; echo "== $N: $M with $V"; node scan/tools/tune-score.mjs light grid "$P" "light-$N" --set "$V" 2>&1 | cut -c1-890; [ -f "light-$N/light.json" ] || exit 1; MAPS+=(--map "$N" "light-$N"); FROM[$N]="$P"; SETS[$N]="$V"
  done
  # (lay=<new name>:<way>[,<knob>=<v>..]: the lidar's returns laid another way, on the first map of made=, the lidar alone unless alone=0 is among its knobs; tune-lay.mjs has the ways)
  if [ ${#LAID[@]} -gt 0 ]; then
    if [ -z "${ALONE:-}" ]; then node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; node scan/tools/tune-score.mjs grid grid2 raw 2>&1 | cut -c1-890; node scan/tools/tune-lay.mjs points grid2 grid 2>&1 | cut -c1-890; rm -rf grid2; fi
    for Q in "${LAID[@]}"; do
      N="${Q%%:*}"; V="${Q#*:}"; M="${V%%,*}"; [[ "$N" =~ ^[a-z0-9]{1,20}$ && "$M" =~ ^[a-z]{1,10}$ && "$V" =~ ^[a-z0-9=.,]+$ ]] || { echo "lay=<new name>:<way>[,<knob>=<v>..]"; exit 1; }
      A=(--way "$M"); [[ "$V" == *alone=* ]] || A+=(--alone 1); [[ "$V" == *,* ]] && for w in $(tr , ' ' <<< "${V#*,}"); do A+=("--${w%%=*}" "${w#*=}"); done
      echo "== $N: the lidar laid by $V"; node --max-old-space-size=8000 scan/tools/tune-lay.mjs lay grid "light-${MADE%%+*}" "light-$N" "${A[@]}" 2>&1 | cut -c1-890; [ -f "light-$N/light.json" ] || exit 1; MAPS+=(--map "$N" "light-$N")
    done
  fi
  # (photos=<an earlier gap run with graph=>: its reading of the photos, not made again)
  if [[ "${READ:-}" =~ ^[a-z0-9]{1,20}$ ]]; then node scan/tools/tune-r2.mjs get got "gapphotos-$READ.npz" > /dev/null || { echo "not read yet: $READ"; exit 1; }; TUNE=(--tune "got/gapphotos-$READ.npz"); GRAPH=""; fi
  if [ -n "$GRAPH" ]; then        # the walks' own photos where that graph has them, as `sky` reads them: to fit on, never to judge by
    [ -n "${ASKED:-}" ] || WALKS="$FIVE"; node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
    for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$W"; [ -d "$P" ] || P="raw-$W"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"; ARGS+=(--walk "raw-$W" "$P"); done
    bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1
    timeout 1800 python -I -u scan/tools/tune_gap.py photos "gapphotos-$RUN.npz" grid "${ARGS[@]}" 2>&1 | cut -c1-890; [ -f "gapphotos-$RUN.npz" ] && { TUNE=(--tune "gapphotos-$RUN.npz"); node scan/tools/tune-r2.mjs put "gapphotos-$RUN.npz"; }; rm -rf pics
  fi
  # (cross=<map>[,<knob>=<v>..] and thin=<new name>:<map>[,<knob>=<v>..]: the plant solved for from the walks' own photos (tune_thin.py), each walk left out in turn, and as one more map; never by the twin's frames)
  E_=evidence; [ -n "${ALONE:-}" ] && E_=-
  for Q in "${CROSS[@]}"; do
    M="${Q%%,*}"; A=(); [[ "$Q" =~ ^[a-z0-9=.,]+$ && ${#TUNE[@]} -gt 0 && -d "light-$M" ]] || { echo "cross=<map>[,<knob>=<v>..] with photos= or graph="; exit 1; }; [[ "$Q" == *,* ]] && for w in $(tr , ' ' <<< "${Q#*,}"); do A+=("--${w%%=*}" "${w#*=}"); done
    echo "== $M, each walk left out in turn: $Q"; timeout 2400 python -I -u scan/tools/tune_thin.py cross "${TUNE[1]}" grid $E_ "light-$M" "cross-$RUN-$M.json" "${A[@]}" 2>&1 | cut -c1-890; [ -f "cross-$RUN-$M.json" ] && node scan/tools/tune-r2.mjs put "cross-$RUN-$M.json"
  done
  for Q in "${THIN[@]}"; do
    N="${Q%%:*}"; V="${Q#*:}"; M="${V%%,*}"; A=(); [[ "$N" =~ ^[a-z0-9]{1,20}$ && "$V" =~ ^[a-z0-9=.,]+$ && ${#TUNE[@]} -gt 0 && -d "light-$M" ]] || { echo "thin=<new name>:<map>[,<knob>=<v>..] with photos= or graph="; exit 1; }; [[ "$V" == *,* ]] && for w in $(tr , ' ' <<< "${V#*,}"); do A+=("--${w%%=*}" "${w#*=}"); done
    echo "== $N: $M solved for by the photos, $V"; timeout 2400 python -I -u scan/tools/tune_thin.py fit "${TUNE[1]}" grid $E_ "light-$M" "light-$N" "${A[@]}" 2>&1 | cut -c1-890; [ -f "light-$N/light.json" ] || exit 1; MAPS+=(--map "$N" "light-$N"); OF[$N]="$M"
  done
  # (carry=<new name>:<a thin's name>: that solve as the map would hold it: its words (S4's own maker), in a copy of the record it was solved from, fused by the live fusing; judged beside the rest, and told how near it comes to the solved light itself)
  for Q in "${CARRY[@]}"; do
    IFS=: read -r N V <<< "$Q"; [[ "$N" =~ ^[a-z0-9]{1,20}$ && "$V" =~ ^[a-z0-9]{1,20}$ && -n "${OF[$V]:-}" && -n "${FROM[${OF[$V]}]:-}" ]] || { echo "carry=<new name>:<the name of a thin= solved from a made map>"; exit 1; }
    # (a map that holds words already is solved from its record read without them, as=<name>:now:solved_read=0; the new words are to be read, so that one number is not handed on)
    M="${OF[$V]}"; A=(); S="$(tr , '\n' <<< "${SETS[$M]:-}" | { grep -vi '^solved_read=' || true; } | paste -sd , -)"; [ -n "$S" ] && A=(--set "$S"); P="carried-$N"; [ -d "${FROM[$M]}" ] || P="carried-$N.json"; echo "== $N: $V as the map's record would carry it"
    node scan/tools/plants-solved.mjs make grid "light-$M" "light-$V" "solved-$N.json" 2>&1 | cut -c1-890; [ -f "solved-$N.json" ] || exit 1
    node scan/tools/plants-solved.mjs put "solved-$N.json" "${FROM[$M]}" "$P" && node scan/tools/tune-score.mjs light grid "$P" "light-$N" "${A[@]}" 2>&1 | cut -c1-890; [ -f "light-$N/light.json" ] || exit 1
    node scan/tools/plants-solved.mjs near grid "light-$M" "light-$V" "light-$N" 2>&1 | cut -c1-890; MAPS+=(--map "$N" "light-$N"); OF[$N]="$M"; rm -rf "$P"
  done
  # (base=<name>[+<name>..]: the map the others are set beside, else the first of made=; with more than one, all of it once beside each)
  judge_() { # <words before the maps...> -- : tune_gap.py judge on every map, beside each base in turn
    local B I Q J; for B in ${BASE:-${MAPS[1]}}; do
      [ -f "light-$B/light.json" ] || { echo "no such map: $B"; exit 1; }; Q=(--map "$B" "light-$B"); for ((I = 0; I < ${#MAPS[@]}; I += 3)); do [ "${MAPS[I+1]}" = "$B" ] || Q+=("${MAPS[@]:I:3}"); done
      J="gap-$RUN.json"; [ "$B" = "${BASE%% *}" ] || [ -z "${BASE:-}" ] || J="gap-$RUN-$B.json"
      [ -n "${BASE:-}" ] && echo "=== BESIDE $B"; python -I scan/tools/tune_gap.py judge "$1" grid $E_ "$J" "${@:2}" "${Q[@]}" "${KN[@]}" 2>&1 | cut -c1-890; [ -f "$J" ] || exit 1; node scan/tools/tune-r2.mjs put "$J"
    done; }
  BASE="${BASE:-}"; BASE="${BASE//+/ }"
  echo "=============================================================="
  # (slide=<map>[+<map>..]: whether all the plant stands slid from where the pictures have it; who=<map>[+..]: what makes the shade where the pictures see clear sky (tune_phantom.py); by the twin's frames, or on a lot with no twin by the walks' photos, each walk by itself; `slide` by the walks' photos once more where there are both. No comparing of maps with it. Places and directions stay in the private file)
  # (roof=<map>[+<map>..]: how tall and how wide the roofs stand by the pictures, and roofs by height (roofs.mjs) beside the cubes on the same lines (tune_roof.py). The out file says where each roof is: private)
  if [ -n "$ROOF" ]; then
    python -I scan/tools/tune_roof.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890
    if [ -n "${ALONE:-}" ]; then LOOK="${TUNE[1]:-}"; W=(); [ -n "$LOOK" ] || { echo "photos= or graph= is needed"; exit 1; }; else LOOK="got/skyframes-$SK.npz"; W=(--twin-map "got/$TIE-twin-map.json")
      [ -f grid/grid-ptX.i32 ] || { node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; node scan/tools/tune-score.mjs grid grid2 raw 2>&1 | cut -c1-890; node scan/tools/tune-lay.mjs points grid2 grid 2>&1 | cut -c1-890; rm -rf grid2; }; fi
    A=(); D=(); for M in ${ROOF//+/ }; do [ -f "light-$M/light.json" ] || { echo "no such map: $M"; exit 1; }; A+=(--map "$M" "light-$M"); D+=("light-$M"); done
    node --max-old-space-size=8000 scan/tools/tune-roofs.mjs grid "${D[@]}" 2>&1 | cut -c1-890; [ -f "${D[0]}/light-roofs.f32" ] || exit 1
    echo "=== HOW TALL AND HOW WIDE THE ROOFS STAND"; timeout 5400 python -I -u scan/tools/tune_roof.py "$LOOK" grid $E_ "roof-$RUN.json" "${A[@]}" "${W[@]}" 2>&1 | cut -c1-890
    [ -z "${ALONE:-}" ] && [ ${#TUNE[@]} -gt 0 ] && { echo "=== THE SAME BY THE WALKS' OWN PHOTOS"; timeout 5400 python -I -u scan/tools/tune_roof.py "${TUNE[1]}" grid $E_ "roof-$RUN-photos.json" "${A[@]}" 2>&1 | cut -c1-890; }
    for J in "roof-$RUN.json" "roof-$RUN-photos.json"; do [ -f "$J" ] && node scan/tools/tune-r2.mjs put "$J"; done; [ -f "roof-$RUN.json" ]; exit $?
  fi
  # (walls=<map>[+<map>..]: which of the walks' own walls and decks stand where the pictures see sky, and why, piece by piece, and what laying them another way is worth (tune_walls.py). The out file says where each piece is: private)
  if [ -n "$WALLS" ]; then
    # (tops=yes, asked for first so that a fault costs no hour: Pillow is what surfaces.py's own parts need, and its self-test runs that)
    if [ -n "$TOPS" ]; then T=(); [[ "$BESIDE" =~ ^[a-z0-9]{0,20}$ ]] || { echo "beside=<run>"; exit 1; }; for M in ${WALLS//+/ }; do [ -f "${FROM[$M]:-none}/square-tops.npz" ] && T+=(--map "$M" "${FROM[$M]}" "light-$M"); done; [ ${#T[@]} -gt 0 ] || { echo "no map of walls= says how its squares were made: task make, study=default+tops"; exit 1; }
      [ -z "$BESIDE" ] || node scan/tools/tune-r2.mjs get got "tops-$BESIDE.json" > /dev/null || { echo "not read yet: $BESIDE"; exit 1; }
      python -I -c "import PIL" 2> /dev/null || pip install --quiet pillow; python -I scan/tools/tune_tops.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; fi
    python -I scan/tools/tune_walls.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890
    if [ -n "${ALONE:-}" ]; then LOOK="${TUNE[1]:-}"; W=(); [ -n "$LOOK" ] || { echo "photos= or graph= is needed"; exit 1; }; else LOOK="got/skyframes-$SK.npz"; W=(--twin-map "got/$TIE-twin-map.json"); fi
    A=(); for M in ${WALLS//+/ }; do [ -f "light-$M/light.json" ] || { echo "no such map: $M"; exit 1; }; P="${FROM[$M]:-${FROM[${OF[$M]:-none}]:-}}"; [ -n "$P" ] || { echo "the record $M was made from is not here"; exit 1; }
      V="${SETS[$M]:-${SETS[${OF[$M]:-none}]:-}}"; S=(); [ -n "$V" ] && S=(--set "$V"); [ -n "$ONROOF" ] && S+=(--roofs out); node --max-old-space-size=8000 scan/tools/tune-walls.mjs grid "light-$M=$P" "${S[@]}" 2>&1 | cut -c1-890; [ -f "light-$M/light-walls-base.f32" ] || exit 1; A+=(--map "$M" "light-$M"); done
    [ -n "$ONROOF" ] && W+=(--roofs); PW=(); [ -n "$ONROOF" ] && PW=(--roofs)
    echo "=== THE WALKS' WALLS AND DECKS"; timeout 7200 python -I -u scan/tools/tune_walls.py "$LOOK" grid $E_ "walls-$RUN.json" "${A[@]}" "${W[@]}" 2>&1 | cut -c1-890
    [ -z "${ALONE:-}" ] && [ ${#TUNE[@]} -gt 0 ] && { echo "=== THE SAME BY THE WALKS' OWN PHOTOS"; timeout 7200 python -I -u scan/tools/tune_walls.py "${TUNE[1]}" grid $E_ "walls-$RUN-photos.json" "${A[@]}" "${PW[@]}" 2>&1 | cut -c1-890; }
    for J in "walls-$RUN.json" "walls-$RUN-photos.json"; do [ -f "$J" ] && node scan/tools/tune-r2.mjs put "$J"; done; [ -f "walls-$RUN.json" ] || exit 1
    # (roofs=out beside walls=, 2026-12-25: the walls the fusing drops because the lidar has a roof there told by themselves, and a map fused with built_over_lidar=1 told with a place of their own; far=1 beside tops=yes: what stands far from the lidar's outline in a column of its own)
    # (tops=yes beside walls=: how those walls and decks were made, the false pieces beside those that stand (tune_tops.py), of each map made with study=default+tops; beside=<a run with tops=yes on the other lot>: the two lots together. The out file says where: private)
    [ -n "$TOPS" ] || exit 0
    if [ -n "${ALONE:-}" ]; then J=(--judge "photos=walls-$RUN.json"); else J=(); [ -f "walls-$RUN-photos.json" ] && J=(--judge "photos=walls-$RUN-photos.json"); J+=(--judge "captures=walls-$RUN.json"); fi
    echo "=== HOW THEY WERE MADE"
    timeout 3600 python -I -u scan/tools/tune_tops.py read "tops-$RUN.json" grid $E_ "${T[@]}" "${J[@]}" "${FAR[@]}" 2>&1 | cut -c1-890; [ -f "tops-$RUN.json" ] || exit 1; node scan/tools/tune-r2.mjs put "tops-$RUN.json"
    if [ -n "$BESIDE" ]; then echo "=== THE TWO LOTS TOGETHER"; python -I -u scan/tools/tune_tops.py pool "got/tops-$BESIDE.json" "tops-$RUN.json" "${FAR[@]}" 2>&1 | cut -c1-890; fi
    exit 0
  fi
  if [ -n "$SLIDE$WHO" ]; then
    python -I scan/tools/tune_phantom.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890
    if [ -n "${ALONE:-}" ]; then LOOK="${TUNE[1]:-}"; W=(); [ -n "$LOOK" ] || { echo "photos= or graph= is needed"; exit 1; }; else LOOK="got/skyframes-$SK.npz"; W=(--twin-map "got/$TIE-twin-map.json"); fi
    PH=(); [ -z "${ALONE:-}" ] && [ ${#TUNE[@]} -gt 0 ] && PH=(--photos "${TUNE[1]}")
    for M in ${SLIDE//+/ }; do [ -f "light-$M/light.json" ] || { echo "no such map: $M"; exit 1; }
      echo "=== IS $M SLID FROM THE PICTURES"; python -I -u scan/tools/tune_phantom.py slide "$LOOK" grid $E_ "slide-$RUN-$M.json" --map "$M" "light-$M" "${W[@]}" 2>&1 | cut -c1-890
      [ ${#PH[@]} -gt 0 ] && { echo "=== THE SAME BY THE WALKS' OWN PHOTOS"; python -I -u scan/tools/tune_phantom.py slide "${TUNE[1]}" grid $E_ "slide-$RUN-$M-photos.json" --map "$M" "light-$M" 2>&1 | cut -c1-890; }
      for J in "slide-$RUN-$M.json" "slide-$RUN-$M-photos.json"; do [ -f "$J" ] && node scan/tools/tune-r2.mjs put "$J"; done
    done
    for M in ${WHO//+/ }; do [ -f "light-$M/light.json" ] || { echo "no such map: $M"; exit 1; }; P="${FROM[$M]:-${FROM[${OF[$M]:-none}]:-}}"; PL=(); [ -n "$P" ] && PL=(--plants "$P")
      echo "=== WHAT MAKES THE PHANTOM SHADE OF $M"; python -I -u scan/tools/tune_phantom.py who "$LOOK" grid $E_ "phantom-$RUN-$M.json" --map "$M" "light-$M" "${W[@]}" "${PH[@]}" "${PL[@]}" 2>&1 | cut -c1-890
      [ -f "phantom-$RUN-$M.json" ] && node scan/tools/tune-r2.mjs put "phantom-$RUN-$M.json"
    done; exit 0
  fi
  if [ -n "${DENSE:-}" ]; then
    F="light-${MADE%%+*}"; [ -n "${ALONE:-}" ] || { echo "== BY THE TWIN'S OWN FRAMES"; python -I scan/tools/tune_gap.py dense "got/skyframes-$SK.npz" grid evidence "dense-$RUN.json" "$F" --twin-map "got/$TIE-twin-map.json" "${KN[@]}" 2>&1 | cut -c1-890; }
    [ ${#TUNE[@]} -gt 0 ] && { echo "== BY THE WALKS' OWN PHOTOS"; python -I scan/tools/tune_gap.py dense "${TUNE[1]}" grid "$([ -n "${ALONE:-}" ] && echo - || echo evidence)" "dense-$RUN-photos.json" "$F" "${KN[@]}" 2>&1 | cut -c1-890; }
    for J in "dense-$RUN.json" "dense-$RUN-photos.json"; do [ -f "$J" ] && node scan/tools/tune-r2.mjs put "$J"; done; exit 0
  fi
  if [ -n "${ALONE:-}" ]; then judge_ "${TUNE[1]}"; exit 0; fi
  judge_ "got/skyframes-$SK.npz" --twin-map "got/$TIE-twin-map.json" "${TUNE[@]}"; exit 0
fi
if [ "$WHAT" = eaves ]; then   # how much roof edge stands against the sky in the walks' photos (eaves.py): a count, and nothing is made of it
  GRAPH=""; EV=""; KN=(); W=(); for w in "$@"; do case "$w" in made=*) MADE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; lockbox=yes) LOCKBOX=--lockbox ;; stands=*) for N in $(echo "${w#*=}" | tr + ' '); do [[ "$N" =~ ^[0-9]{13}$ ]] || { echo "stands=<walk>"; exit 1; }; W+=(--stands "$N"); done ;; selftest=yes) SELF=yes ;; *=*) KN+=("--${w%%=*}" "${w#*=}") ;; *) echo "not a word this knows: $w"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN$TIE$EV" =~ ^[a-z0-9]*$ ]] || { echo "made=<map> graph=<run> [clean=<run> tie=<run>] [evidence=<score run>]"; exit 1; }
  python -I scan/tools/eaves.py --knobs "${KN[@]}" || exit 1      # (a knob it does not know is said before anything is fetched)
  if [ -n "$SELF" ]; then python -I scan/tools/eaves.py --selftest quick > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  if [ -n "$CLEAN" ]; then node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; W+=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"); fi
  if [ -n "$EV" ]; then mkdir -p told; node scan/tools/tune-r2.mjs get got "evidence-$EV.tar" > /dev/null && tar -xf "got/evidence-$EV.tar" -C told || exit 1; rm -f "got/evidence-$EV.tar"; W+=(--evidence told/grid told/evidence); fi
  # (the rival: the lidar's roofs by their planes, on a grid with its returns. Without it the count still stands, and says so)
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true; node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; rm -rf grid; node scan/tools/tune-score.mjs grid grid raw 2>&1 | cut -c1-890
  if node --max-old-space-size=6000 scan/tools/tune-roofs.mjs --alone grid rival 2>&1 | cut -c1-890 && [ -f rival/light-roofs.f32 ]; then W+=(--roofs grid rival); else echo "NO RIVAL: the lidar's roofs could not be made here"; fi
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
  for N in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"; ARGS+=(--walk "raw-$N" "$P"); done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1
  echo "=============================================================="
  timeout 5400 python -I -u scan/tools/eaves.py run "eaves-$RUN.json" "maps-$MADE" "${ARGS[@]}" "${W[@]}" $LOCKBOX "${KN[@]}" 2>&1 | cut -c1-890; [ -f "eaves-$RUN.json" ] || exit 1
  node scan/tools/tune-r2.mjs put "eaves-$RUN.json"; exit 0
fi
if [ "$WHAT" = shapes ] && [[ " $* " == *" why=split "* ]]; then   # which step of surfaces.py, which walks and which looks the false solid past the twin's walls comes of, for one made map or for two under one tie (walls_split.py; docs/TWIN-TUNING.md 6.100): a print, and no map reads it
  GRAPH=""; ST=""; EV=""; BY=""; OT=""; OE=""; THICK=""; BOX=""; LOOK=yes; SELF=yes; for w in "$@"; do case "$w" in why=split) ;; thick=yes) THICK=yes ;; lockbox=yes) BOX=yes ;; made=*) MADE="${w#*=}" ;; beside=*) BY="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; othertie=*) OT="${w#*=}" ;; otherevidence=*) OE="${w#*=}" ;; stands=*) ST="${w#*=}" ;; looks=yes) LOOK=yes ;; looks=no) LOOK="" ;; selftest=yes) SELF=yes ;; selftest=whole) SELF=whole ;; selftest=no) SELF="" ;; *) echo "not a word why=split knows: $w (no number of it is one)"; exit 1 ;; esac; done
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; TIE="${TIE:-$CLEAN}"; for w in "$MADE" "$CLEAN" "$TIE" "$EV" "${BY:-x}" "${GRAPH:-x}" "${OT:-x}" "${OE:-x}"; do [[ "$w" =~ ^[a-z0-9]{1,20}$ ]] || { echo "why=split made=<map> [beside=<the older map>] graph=<run> clean=<run> [tie=<run>] evidence=<score run> [othertie=<run> otherevidence=<score run>] [stands=<walk>] [looks=no] [thick=yes] [lockbox=yes] [selftest=no|whole]"; exit 1; }; done; [ -z "$THICK" ] || [ -n "$LOOK" ] || { echo "thick=yes asks the looks: not with looks=no"; exit 1; }; [ -z "$BOX" ] || [ -n "$BY" ] || { echo "lockbox=yes judges a map made with a word of 6.101 beside the same without: beside="; exit 1; }; [ -z "$LOOK" ] || [ -n "$GRAPH" ] || { echo "the looks want graph=<the laying the map was made on>; looks=no goes without"; exit 1; }; [ "${OT:+a}" = "${OE:+a}" ] || { echo "othertie= and otherevidence= go together: evidence is of the tie it was made by"; exit 1; }; ARGS=(${THICK:+--why} ${BOX:+--lockbox})
  if [ -n "$ST" ]; then [[ "$ST" =~ ^[0-9]{13}$ && ",$WALKS," == *",$ST,"* && -n "$LOOK" ]] || { echo "stands=<one of the walks named>, and only with the looks"; exit 1; }; ARGS+=(--stands "$ST"); fi
  [ "$SELF" != whole ] || python -I -c "import PIL" 2> /dev/null || pip install --quiet pillow || exit 1      # (surfaces.py wants it, and this task's step does not bring it)
  if [ -n "$SELF" ]; then python -I scan/tools/walls_split.py --selftest "${SELF#yes}" > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -3 self.txt | cut -c1-890; fi
  for M in "$MADE" ${BY:+"$BY"}; do [ -d "maps-$M" ] || node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && { [ -d "maps-$M" ] || tar -xf "got/maps-$M.tar"; } && [ -f "maps-$M/structures.json" ] && [ -f "maps-$M/surfaces-map.json" ] && [ -f "maps-$M/lidar-built.json" ] || { echo "not made yet, or without its walls: $M"; exit 1; }; rm -f "got/maps-$M.tar"; done; [ -z "$BY" ] || ARGS+=(--beside "maps-$BY")
  node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" ${OT:+"$OT-twin-map.json"} > /dev/null || exit 1; for E in "$EV" ${OE:+"$OE"}; do mkdir -p "told-$E"; node scan/tools/tune-r2.mjs get got "evidence-$E.tar" > /dev/null && tar -xf "got/evidence-$E.tar" -C "told-$E" || exit 1; rm -f "got/evidence-$E.tar"; done; [ -z "$OT" ] || ARGS+=(--other "got/$OT-twin-map.json" "told-$OE/grid" "told-$OE/evidence")
  if [ -n "$LOOK" ]; then
    node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/key-*.rdepth' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
    for N in ${WALKS//,/ }; do
      node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"
      G="mend-$N"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$N.tar" 2>&1); then tar -xf "got-mend/mend-$N.tar" || exit 1; elif [[ "$HAVE" != *"not kept yet: mend-$N.tar"* ]]; then echo "  $N: its mended depth could not be fetched, which does not say that it has none: nothing read, run it again"; exit 1; else echo "  $N: no mended depth kept, its own asked"; G="own-$N"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$N"/keys-*.json "$G/"; fi; rm -rf got-mend
      ARGS+=(--walk "raw-$N" "$P" "$G")
    done
    bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1
  fi; echo "=============================================================="
  timeout 7200 python -I -u scan/tools/walls_split.py run "walls-split-$RUN.json" "maps-$MADE" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" --evidence "told-$EV/grid" "told-$EV/evidence" "${ARGS[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "walls-split-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
  node scan/tools/tune-r2.mjs put "walls-split-$RUN.json"; exit 0
fi
if [ "$WHAT" = shapes ] && [[ " $* " == *" why=looks "* ]]; then   # do the walks' near looks stand nearer the twin's walls than the 3D file's dots, and at which step is that lost; and how many holes only confirmed dots leave (wall_looks.py; docs/TWIN-TUNING.md 6.124): a print, nothing kept, and no map reads it. No walk, photo or lidar is fetched
  HOLES=""; FACES=""; for w in "$@"; do case "$w" in why=looks) ;; faces=yes) FACES=yes ;; made=*) MADE="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; holes=*) HOLES="${w#*=}" ;; *) echo "not a word why=looks knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  [[ "$MADE" =~ ^[a-z0-9]{1,20}[+][a-z0-9]{1,20}$ && "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ && "$HOLES" =~ ^([a-z0-9]{1,20}([+][a-z0-9]{1,20})*)?$ ]] || { echo "why=looks made=<the six walks' map>+<the five older walks' map>, both with the study word wall-looks, clean=<run> [tie=<run>] [holes=<kept map>[+..]] [faces=yes]"; exit 1; }
  [ -z "$FACES" ] || [[ "$HOLES" =~ ^[a-z0-9]{1,20}$ ]] || { echo "faces=yes is asked of three maps (docs/TWIN-TUNING.md 6.127 (4)): holes=<the one kept map made as the live one is>"; exit 1; }
  [ -z "$FACES" ] || { node scan/tools/wall-faces.mjs --selftest > self-faces.txt 2>&1 || { tail -5 self-faces.txt | cut -c1-890; echo "THE SELF-TEST OF THE WALL FACES FAILED: nothing read"; exit 1; }; tail -1 self-faces.txt; }
  python -I scan/tools/wall_looks.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt
  node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || { echo "the twin $CLEAN or its tie $TIE is not kept: NOTHING READ"; exit 1; }; H=()
  for M in ${MADE/+/ } ${HOLES//+/ }; do [ -d "maps-$M" ] && { echo "the map $M is named twice"; exit 1; }; { node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" "maps-$M/mapcloud.bin" 2> /dev/null; } || { echo "not kept, or without its 3D view: $M. NOTHING READ"; exit 1; }
    case "+$MADE+" in *"+$M+"*) tar -xf "got/maps-$M.tar" "maps-$M/wall-looks.npz" 2> /dev/null || { echo "$M was made without the study word wall-looks: NOTHING READ"; exit 1; } ;; *) H+=("$M=maps-$M") ;; esac; rm -f "got/maps-$M.tar"; done
  S=("${MADE%%+*}=maps-${MADE%%+*}/mapcloud.bin"); for M in "${H[@]}"; do S+=("${M%%=*}=${M#*=}/mapcloud.bin"); done; node scan/tools/clear-view.mjs sheet "${S[@]}" 2>&1 | cut -c1-400; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
  B=(); if [ -n "$FACES" ]; then      # (6.127, step 0: print B by the three files alone, then print A, a line of wall_looks.py's, then the word)
    echo "=============================================================="; timeout 5400 node scan/tools/wall-faces.mjs read faces "${MADE%%+*}=maps-${MADE%%+*}/mapcloud.bin" "${MADE#*+}=maps-${MADE#*+}/mapcloud.bin" "$HOLES=maps-$HOLES/mapcloud.bin" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "print B died: NO WORD"; exit 1; }; B=(--best best.json); fi
  echo "=============================================================="; timeout 3600 python -I -u scan/tools/wall_looks.py read "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "maps-${MADE%%+*}" "maps-${MADE#*+}" --sheet sheet "${H[@]}" "${B[@]}" 2>&1 | cut -c1-890; R="${PIPESTATUS[0]}"; [ "$R" = 0 ] && [ -n "$FACES" ] || exit "$R"
  { tar -cf "wall-faces-$RUN.tar" faces best.json && node scan/tools/tune-r2.mjs put "wall-faces-$RUN.tar"; } || { echo "print A's figures or the faces could not be kept, and step 1 is to read these very files: NO WORD"; exit 1; }
  echo "=============================================================="; node scan/tools/wall-faces.mjs word best.json faces/told.json 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
fi
if [ "$WHAT" = shapes ] && [[ " $* " == *" why=faces "* ]]; then   # STEP 1 OF THE WALLS AS FACES: the faces a run of why=looks faces=yes kept, held once to the clean twin: F1 to F6 by the six walks and by the five, and THE WORD (wall_faces_judge.py; docs/TWIN-TUNING.md 6.127 (4), (8)). A print; no map and no page reads it, no walk, photo or lidar is fetched
  FROM=""; AGAIN=""; for w in "$@"; do case "$w" in why=faces) ;; from=*) FROM="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; again=yes) AGAIN=yes ;; *) echo "not a word why=faces knows: $w (no number of the rule is one)"; exit 1 ;; esac; done
  for w in "$FROM" "$CLEAN" "$TIE"; do [[ "$w" =~ ^[a-z0-9]{1,20}$ ]] || { echo "why=faces from=<the run of why=looks faces=yes that kept the faces> clean=<run> tie=<run> [again=yes: only once what was wrong with the reader is mended]"; exit 1; }; done; J="wall-faces-judged-$FROM.json"
  python -I scan/tools/wall_faces_judge.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890
  if [ -z "$AGAIN" ]; then if HAVE=$(node scan/tools/tune-r2.mjs get got "$J" 2>&1); then echo "the faces of $FROM have been held to the twin already, and the rule has them held once: NOTHING READ"; exit 1; elif [[ "$HAVE" != *"not kept yet: $J"* ]]; then echo "the store does not say whether these faces were held already: NOTHING READ, run it again"; exit 1; fi; fi
  node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz" > /dev/null || { echo "the twin $CLEAN, its air or its tie $TIE is not kept: NOTHING READ"; exit 1; }
  mkdir -p kept; { node scan/tools/tune-r2.mjs get got "wall-faces-$FROM.tar" > /dev/null && tar -xf "got/wall-faces-$FROM.tar" -C kept; } || { echo "no faces kept by a run $FROM: NOTHING READ"; exit 1; }
  MAPS=$(node -p "Object.keys(JSON.parse(require('fs').readFileSync('kept/faces/told.json', 'utf8')).maps).join(' ')" < /dev/null) && [[ "$MAPS" =~ ^[a-z0-9]{1,20}\ [a-z0-9]{1,20}\ [a-z0-9]{1,20}$ ]] || { echo "the kept faces do not say of which three maps they are: NOTHING READ"; exit 1; }; F=()
  for M in $MAPS; do { node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" "maps-$M/mapcloud.bin" 2> /dev/null; } || { echo "not kept, or without its 3D view: $M. NOTHING READ"; exit 1; }; rm -f "got/maps-$M.tar"; F+=("$M=maps-$M/mapcloud.bin"); done
  echo "=============================================================="; timeout 5400 python -I -u scan/tools/wall_faces_judge.py read "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "got/$CLEAN-air-locked.npz" "got/$CLEAN-air-second.npz" kept "$J" "${F[@]}" 2>&1 < /dev/null | cut -c1-890 | tee said.txt | sed '/^THE WORD OF STEP 1/d'
  [ "${PIPESTATUS[0]}" = 0 ] && [ -s "$J" ] && grep -q '^THE WORD OF STEP 1' said.txt || { echo "THE READER DIED: NO WORD"; exit 1; }; node scan/tools/tune-r2.mjs put "$J" || { echo "what was read, and the places the owner is to be shown, could not be kept: NO WORD, run it again"; exit 1; }
  grep '^THE WORD OF STEP 1' said.txt; exit 0
fi
if [ "$WHAT" = shapes ] && [[ " $* " == *" why="* ]]; then   # what made the false solid past the twin's walls, and the walls' faces by the walks' own depth (walls_why.py; docs/TWIN-TUNING.md 6.90): a print, and no map reads it. The photos and their depth are fetched as `undersides` fetches them
  GRAPH=""; ST=""; EV=""; WAS=""; FIRST=""; ALL=""; SELF=yes; for w in "$@"; do case "$w" in why=walls) ;; made=*) MADE="${w#*=}" ;; was=*) WAS="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; lot=first) FIRST=yes ;; stands=*) ST="${w#*=}" ;; together=*) ALL="${w#*=}" ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word why=walls knows: $w (no number of the rule is one)"; exit 1 ;; esac; done
  if [ -n "$ALL" ]; then [[ "$ALL" =~ ^[a-z0-9]{1,20}[+][a-z0-9]{1,20}[+][a-z0-9]{1,20}$ && -z "$MADE$GRAPH$CLEAN$TIE$EV$WAS$ST$FIRST" ]] || { echo "together=<the six walks' run>+<the five's>+<the first lot's>, and no word beside it"; exit 1; }
  else
    [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$WAS" =~ ^[a-z0-9]{0,20}$ ]] || { echo "why=walls made=<map> graph=<run> clean=<run> [tie=<run>] evidence=<score run> [was=<map>] [stands=<walk>]; the first lot: lot=first made=<map> graph=<run>"; exit 1; }
    if [ -n "$FIRST" ]; then [ -z "$CLEAN$TIE$EV" ] || { echo "lot=first has no twin: no clean=, tie= or evidence= with it"; exit 1; }; for N in ${WALKS//,/ }; do [[ ",$FIVE," != *",$N,"* ]] || { echo "lot=first, and walk $N is of the second lot"; exit 1; }; done; W=(--first)
    else TIE="${TIE:-$CLEAN}"; [[ "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ && "$EV" =~ ^[a-z0-9]{1,20}$ ]] || { echo "the lot with a twin wants clean=<run> and evidence=<score run>: the twin says where to ask. On the first lot say lot=first"; exit 1; }
      ONE=""; for N in ${FIVE//,/ }; do [[ ",$WALKS," != *",$N,"* ]] || ONE=yes; done; [ -n "$ONE" ] || { echo "none of the walks named is of the lot with a twin: lot=first is for the other"; exit 1; }; W=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" --evidence told/grid told/evidence); fi
    if [ -n "$ST" ]; then [[ "$ST" =~ ^[0-9]{13}$ && ",$WALKS," == *",$ST,"* ]] || { echo "stands=<one of the walks named>"; exit 1; }; W+=(--stands "$ST"); fi
  fi
  if [ -n "$SELF" ]; then python -I scan/tools/walls_why.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -4 self.txt | cut -c1-890; fi
  if [ -n "$ALL" ]; then F=(); for N in ${ALL//+/ }; do F+=("got/walls-why-$N.json"); done; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" > /dev/null || { echo "not all three are kept"; exit 1; }; echo "=============================================================="; python -I scan/tools/walls_why.py together "${F[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1; exit 0; fi
  for M in "$MADE" ${WAS:+"$WAS"}; do node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" && [ -f "maps-$M/structures.json" ] && [ -f "maps-$M/lidar-built.json" ] || { echo "not made yet, or without its walls: $M"; exit 1; }; rm -f "got/maps-$M.tar"; done; [ -z "$WAS" ] || W+=(--was "maps-$WAS")
  [ -n "$FIRST" ] || { mkdir -p told; node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" "evidence-$EV.tar" > /dev/null && tar -xf "got/evidence-$EV.tar" -C told || exit 1; rm -f "got/evidence-$EV.tar"; }
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/key-*.rdepth' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
  for N in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"
    G="mend-$N"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$N.tar" 2>&1); then tar -xf "got-mend/mend-$N.tar" || exit 1; elif [[ "$HAVE" != *"not kept yet: mend-$N.tar"* ]]; then echo "  $N: its mended depth could not be fetched, which does not say that it has none: nothing read, run it again"; exit 1; else echo "  $N: no mended depth kept, its own asked"; G="own-$N"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$N"/keys-*.json "$G/"; fi; rm -rf got-mend
    ARGS+=(--walk "raw-$N" "$P" "$G")
  done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; echo "=============================================================="
  timeout 7200 python -I -u scan/tools/walls_why.py run "walls-why-$RUN.json" "maps-$MADE" "${ARGS[@]}" "${W[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "walls-why-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
  node scan/tools/tune-r2.mjs put "walls-why-$RUN.json" || exit 1; ! grep -q '"word": "VOID"' "walls-why-$RUN.json" || { echo "VOID: a check failed, and it is no word on the walls (its lines above say which)"; exit 1; }; exit 0
fi
if [ "$WHAT" = edges ] && [[ " $* " == *" marks="* ]]; then   # can a walk's own photos hold its filled depth to its walls (wall_marks.py; the rule, frozen: docs/TWIN-TUNING.md 6.116; no number of it is a word)? A print: one walk, nothing made, no map reads it; the twin judges and is opened last
  GRAPH=""; ST=""; AGAIN=""; ANEW=""; COULD=""; KEPT=wall-marks; POOL=""; LEARNT=""; ALONE=""; STEP0=""; WHYOF=""; TOG=""; JUDGE=(); SELF=yes; for w in "$@"; do case "$w" in marks=yes) ;; learnt=yes) LEARNT=yes; KEPT=learnt-judge; ANEW=yes ;; learnt=?*) LEARNT=yes; ALONE="${w#*=}"; KEPT=learnt-judge; ANEW=yes ;; step0=*) STEP0="${w#*=}" ;; why=?*) WHYOF="${w#*=}" ;; five=net|five=judge) TOG="${w#*=}" ;; could=yes) COULD=--could; KEPT=wall-could; ANEW=yes ;; could=*) POOL="${w#*=}" ;; made=*) MADE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; stands=*) ST="${w#*=}" ;; again=yes) AGAIN=yes ;; mend=again) ANEW=yes ;; selftest=yes) SELF=yes ;; *) echo "not a word marks=yes knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  # (what a run of it is made of, each asked for where it is wanted below)
  # (is it kept? Only a store that says it is not there is a no: one that does not answer ends the run)
  kept() { local S; if S="$(node scan/tools/tune-r2.mjs get got "$1" 2>&1)"; then return 0; fi; [[ "$S" == *"not kept yet"* ]] || { echo "the store did not answer for a kept file: nothing is asked, run it again"; exit 1; }; return 1; }
  cut_it() {   # the net's own cut of the network, tried
    CUT=(); [ "$(id -u)" = 0 ] || CUT=(sudo -n); CUT+=(unshare -n setpriv --reuid "$(id -u)" --regid "$(id -g)" --clear-groups --no-new-privs env -i "PATH=$PATH" "HOME=$HOME" "LD_LIBRARY_PATH=${LD_LIBRARY_PATH:-}")
    "${CUT[@]}" python -I -c '
import os, socket, sys
def way(f, at):      # 0: a way out. 97, 99, 101: no such network, no address, no way
    try:
        s = socket.socket(f); s.settimeout(5); return s.connect_ex((at, 443))
    except OSError as e:
        return e.errno
ok = os.readlink("/proc/self/ns/net") != sys.argv[1] and way(socket.AF_INET, "1.1.1.1") == 101 and way(socket.AF_INET6, "2606:4700:4700::1111") in (97, 99, 101) and not any(k.startswith("CLOUDFLARE") for k in os.environ)
sys.exit(0 if ok else 1)' "$(readlink /proc/self/ns/net)" || { echo "THE NETWORK CANNOT BE CUT for the net on this machine: nothing is fetched, and it does not run with it open (docs/TWIN-TUNING.md 6.118 (9))"; exit 1; }
    echo "THE CUT HOLDS: inside it there is no way out, by either kind of address, and no key."
  }
  g0() {   # the net's weights, and the nine looks of made-up yards
    DA3="https://huggingface.co/depth-anything/DA3-BASE/resolve/f4a6c9b3c95e41c82048423d3493a81ec3fa810e/model.safetensors"; NET=learntnet-e01067dc.safetensors; mkdir -p net; FROM="from the private bucket"
    node scan/tools/tune-r2.mjs get net "$NET" > /dev/null 2>&1 && python -I "$LN" --sum "net/$NET" > sum.txt 2>&1 || { rm -f net/*; FROM="from its makers' page, at one revision"
      curl -fsSL --proto '=https' --proto-redir '=https' --retry 5 --retry-delay 15 --retry-all-errors --connect-timeout 30 --max-time 1500 -o "net/$NET" "$DA3" && python -I "$LN" --sum "net/$NET" > sum.txt 2>&1 || { tail -2 sum.txt 2> /dev/null | cut -c1-300; echo "the net's weights could not be had, or are another file: no photo is fetched"; exit 1; }
      node scan/tools/tune-r2.mjs put "net/$NET" > /dev/null 2>&1 && FROM="$FROM; kept in the private bucket for the next run" || FROM="$FROM; NOT kept in the bucket (it did not answer): the next run fetches them again"; }
    echo "THE NET'S WEIGHTS, $FROM: $(tail -1 sum.txt | cut -c1-200)."
    timeout 3600 python -I "$LN" --selftest "net/$NET" "$@" > g0.txt 2>&1; C=$?; sed -n '/G0, THE NINE LOOKS\|^THE NINE\|OTHER SEEDS/,$p' g0.txt | cut -c1-890
    case "$C" in 0) ;; 3) echo "G0 SAYS NO: the tool is mended or the trial stops. No photo was fetched"; exit 1 ;; *) tail -5 g0.txt | cut -c1-890; echo "G0 DID NOT COME TO ITS END: no word, and no photo was fetched"; exit 1 ;; esac
  }
  anew() {   # <walk>: its depth put back in its pictures, by $LAG
    node scan/tools/twin-r2.mjs parts "$1" "sent-$1" meta.json live.json start.json 'cloud-*' 'labels-*' 'weak-*' 'weaklabels-*' 'track-*' 'keys-*' 'near-*' 'key-*.rdepth' 'key-*.sdepth' 'key-*.depth' 'key-*.sem' 2>&1 | tail -1; [ "${PIPESTATUS[0]}" = 0 ] && [ ! -f "sent-$1/refused.txt" ] || { echo "walk $1: the store did not answer for all of its parts: nothing is made from half a walk, run it again"; exit 1; }
    G="anew-$1"; python -I "$LAG" "sent-$1" "sent-$1" "lag-anew.npz" --mend "$G" --tries 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -d "$G" ] || { echo "not mended"; exit 1; }; rm -rf "sent-$1"
  }
  if [ -n "$POOL" ]; then [[ "$POOL" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20})*$ ]] || { echo "could=yes, or could=<run>+<run>.. of runs kept"; exit 1; }; F=(); for N in ${POOL//+/ }; do F+=("got/wall-could-$N.json"); done; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" > /dev/null || { echo "not all of them are kept"; exit 1; }; echo "=============================================================="; python -I scan/tools/wall_marks.py --could-pool "${F[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"; fi
  if [ -n "$WHYOF$TOG" ]; then   # docs/TWIN-TUNING.md 6.119: why K2 failed on the newest walk, from what is kept; then the five older walks
    NEW=1798666624082; LAG=scan/tools/tune_lag.py; LN=scan/tools/learnt_depth.py; WF=scan/tools/wall_five.py; C2='json.load(open(sys.argv[1]))'
    { [ -z "$WHYOF" ] || [ -z "$TOG" ]; } && [ -z "$LEARNT$COULD" ] || { echo "why=, five=net, five=judge, learnt= and could= are each a run of its own"; exit 1; }
    tested() { local T; for T in "$@"; do timeout 1800 python -I $T > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "A SELF-TEST FAILED (${T##*/}): nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; done; }
    had() {   # <walk>..: the map, and each walk's photos and raw parts; where the graph has them
      local W Y SHORT="the pack named came short or broken: nothing read, run it again"; node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"; node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || { echo "$SHORT"; exit 1; }; mkdir -p pics      # (a file by a name the pack has not is no fault; all else tar says is)
      for W in "$@"; do cat pack/study-pack-* | LC_ALL=C tar -xf - -C pics --wildcards "m1-$W/key-*.jpg" "m1-$W/key-*.sem" "m1-$W/key-*.yk" "m1-$W/key-*.rdepth" "m1-$W/key-*.sdepth" '*/yard-kinds.json' 2> tar.txt || ! grep -qv ': Not found in archive$\|Exiting with failure status due to previous errors$' tar.txt || { echo "$SHORT"; exit 1; }; done; rm -rf pack; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
      for W in "$@"; do [ -d "pics/m1-$W" ] && [ -n "$Y" ] || { echo "the pack named does not hold walk $W's photos, or no names: nothing read"; exit 1; }; [ -f "pics/m1-$W/yard-kinds.json" ] || cp "$Y" "pics/m1-$W/"; node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-"$W".tar.* | tar -xf - || { echo "walk $W's raw parts came short or broken: nothing read, run it again"; exit 1; }; rm -rf got-raw; done; bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; }
    depth_of() { rm -rf "learnt-$2"; node scan/tools/tune-r2.mjs get got "$1" > /dev/null && tar -xf "got/$1" && [ -s "learnt-$2/learnt.json" ] || { echo "the depth kept of walk $2 could not be had: run it again"; exit 1; }; rm -f "got/$1"; }   # <its file> <walk>
    if [ -n "$WHYOF" ]; then
      [[ "$WHYOF" =~ ^[a-z0-9]{1,20}$ && "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && -z "$CLEAN$TIE$STEP0$AGAIN" ]] || { echo "marks=yes why=<the run that kept the net's depth> made=<map> graph=<run> stands=$NEW (no twin is opened: no clean=, no tie=)"; exit 1; }
      [ "$ST" = "$NEW" ] || { echo "why= is asked of the newest walk alone, $NEW (docs/TWIN-TUNING.md 6.119 (2)): REFUSED"; exit 1; }
      if kept "learnt-why-$ST.json"; then echo "WHY K2 FAILED HAS HAD ITS WORD ($(python -I -c "import json, sys; print($C2['word'])" "got/learnt-why-$ST.json")): one word, refused"; exit 1; fi
      SECOND=(); if kept "learnt-whyvoid-$ST.json"; then SECOND=(--second); echo "It was VOID before. This is the one more that 6.119 (2) allows: VOID again is NOT TOLD."; fi
      kept "learnt-ran-$ST.json" && kept "learnt-word-$ST.json" || { echo "the trial of that walk has no word kept: nothing to ask why of"; exit 1; }
      python -I -c "import json, sys; d = $C2; a = d['asked'].split(); sys.exit(not (d['run'] == sys.argv[2] and [a[0], a[1], a[-1]] == sys.argv[3:]))" "got/learnt-ran-$ST.json" "$WHYOF" "$MADE" "$GRAPH" "$PACK" || { echo "that walk's net ran under another name, or with another map, graph or pack: it is asked with that run's own: REFUSED"; exit 1; }
      # (the yards of 6.119 (4): missed, nothing is read, and that they were is kept with the sum of what they were asked of. Missed again by a tool changed since: no print, and the word is NOT TOLD)
      SUM="$(cat scan/tools/wall_why.py scan/tools/wall_marks.py scan/tools/wall_marks_yard.py | sha256sum | cut -c1-64)"; MISS="learnt-whymissed-$ST.json"; if ! timeout 1800 python -I scan/tools/wall_why.py --selftest > self.txt 2>&1; then grep '^  Y[1-6]' self.txt | cut -c1-890; tail -1 self.txt | cut -c1-890; grep -q '^AssertionError: the yards are missed' self.txt || { echo "A SELF-TEST FAILED (wall_why.py): nothing read"; exit 1; }
        if ! kept "$MISS"; then python -I -c 'import json, sys; json.dump(dict(run=sys.argv[1], sum=sys.argv[2]), open(sys.argv[3], "w"))' "$RUN" "$SUM" "$MISS" && node scan/tools/tune-r2.mjs put "$MISS" || exit 1; echo "THE YARDS ARE MISSED: nothing is read. The tool is mended, never the yards or their numbers, and the same words sent once more"; exit 1; fi
        python -I -c "import json, sys; sys.exit($C2['sum'] == sys.argv[2])" "got/$MISS" "$SUM" || { echo "THE YARDS ARE MISSED BY THE SAME TOOL AS BEFORE: it is mended first. Nothing is read"; exit 1; }
        echo '{"word": "NOT TOLD", "missed": true}' > "learnt-why-$ST.json"; node scan/tools/tune-r2.mjs put "learnt-why-$ST.json" || exit 1; echo "THE WORD (docs/TWIN-TUNING.md 6.119 (2), (4)): NOT TOLD: the yards are missed a second time, so there is no print. The five are asked once, by (6), the same bars whichever word it was (5)."; exit 0; fi; tail -1 self.txt | cut -c1-890
      tested "$LAG --selftest"; had "$ST"; anew "$ST"; depth_of "learnt-$WHYOF.tar" "$ST"; echo "=============================================================="
      timeout 3600 python -I -u scan/tools/wall_why.py run "learnt-why-$RUN.json" "maps-$MADE" --walk "raw-$ST" "pics/m1-$ST" "$G" --learnt "learnt-$ST" ${SECOND[@]+"${SECOND[@]}"} 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "learnt-why-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
      K="learnt-why-$ST.json"; ! grep -q '"word": "VOID"' "learnt-why-$RUN.json" || K="learnt-whyvoid-$ST.json"; [ "$K" = "learnt-why-$RUN.json" ] || cp "learnt-why-$RUN.json" "$K"; node scan/tools/tune-r2.mjs put "$K" && node scan/tools/tune-r2.mjs put "learnt-why-$RUN.json" || exit 1; [[ "$K" != *void* ]] || { echo "VOID: a check of the tool failed, and it is no word on why (its lines above say which)"; exit 1; }; exit 0
    fi
    # THE FIVE. What can stop them without a photo is asked first
    [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ && "$STEP0" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20}){5}$ && -z "$ST" ]] || { echo "marks=yes five=net|judge step0=<the six runs of could=yes, by +> made=<map> graph=<run> clean=<run> [tie=<run>] (no stands=: the five are named by the rule)"; exit 1; }
    [ -z "$AGAIN" ] || [ "$TOG" = net ] || { echo "the five are judged once: again=yes goes with five=net alone"; exit 1; }
    if kept five-word.json; then echo "THE FIVE HAVE HAD THEIR WORD ($(python -I -c "import json, sys; print($C2['word'])" got/five-word.json)): one print, no second: REFUSED"; exit 1; fi
    kept "learnt-why-$NEW.json" || { echo "why K2 failed comes first (marks=yes why=<run>, docs/TWIN-TUNING.md 6.119 (5)): REFUSED"; exit 1; }; W="$(python -I -c "import json, sys; print($C2['word'])" "got/learnt-why-$NEW.json")" || exit 1
    case "$W" in "THE GATE" | "MOSTLY SHARED" | "NOT TOLD") echo "WHY K2 FAILED, kept: $W. So the five are asked (6.119 (5))." ;; *) echo "why K2 failed says $W: the five are not asked, CLOSED for good (6.119 (5)): REFUSED"; exit 1 ;; esac
    F=(); for N in ${STEP0//+/ }; do F+=("got/wall-could-$N.json"); done; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" > /dev/null || { echo "not all six runs of step 0 are kept, or the store did not answer"; exit 1; }
    python -I scan/tools/wall_marks.py --could-pool "${F[@]}" > pool.txt 2>&1 && grep -q "^STEP 0 WORD, THE SIX TOGETHER: THE TRIAL, ONCE" pool.txt || { tail -2 pool.txt | cut -c1-890; echo "step 0 of the six together does not say THE TRIAL, ONCE: REFUSED"; exit 1; }; grep "^STEP 0 WORD, THE SIX" pool.txt | cut -c1-300
    READ="$(python -I -c 'import json, sys; print(next(d.get("read", "likely") for d in map(json.load, map(open, sys.argv[2:])) if d["walk"] == sys.argv[1]))' "$NEW" "${F[@]}")" || exit 1
    ASKED="$MADE $GRAPH $CLEAN $TIE $STEP0 $PACK"; JUDGED="$(cat "$WF" scan/tools/wall_why.py scan/tools/wall_marks.py scan/tools/tune_dots.py scan/tools/tune_clean.py scan/tools/tune_lag.py | sha256sum | cut -c1-64)"; echo "THE JUDGE OF THE FIVE, its sum: $JUDGED"
    for N in 1796846156385 1796674435810 1796506957481 1796332044737 1796247961444; do ! kept "five-ran-$N.json" || true; done
    planned() { python -I "$WF" plan got "$ASKED" "${1:-}" > plan.txt || { cut -c1-300 plan.txt; exit 1; }; mapfile -t TODO < plan.txt; }
    ran() { python -I -c 'import json, os, sys; f, run, second, asked, judge, out = sys.argv[1:]; old = json.load(open(f)) if os.path.exists(f) else None; d = dict(old, **{k: json.load(open(out))[k] for k in ("word", "void")}) if out else dict(run=run, second=second, asked=asked, judge=judge, word=None, before=old); json.dump(d, open(f, "w"))' "got/five-ran-$1.json" "$2" "$3" "$ASKED" "$JUDGED" "${4:-}" && node scan/tools/tune-r2.mjs put "got/five-ran-$1.json"; }   # <walk> <run> <second> [<its order>]
    if [ "$TOG" = net ]; then
      planned "$AGAIN"; DO=(); NETS=""; for L in "${TODO[@]}"; do read -r N D _ <<< "$L"; case "$D" in net) DO+=("$N"); NETS=yes ;; order) DO+=("$N") ;; esac; echo "  walk $N: $(case "$D" in net) echo "its net is to be run" ;; order) echo "its net has run; whether it is in order is to be asked" ;; pass) echo "in order, and kept" ;; void) echo "VOID, and kept: mended, again=yes runs it once more" ;; dead) echo "VOID twice: it counts as today's depth" ;; esac)"; done
      if [ "${#DO[@]}" -gt 0 ]; then
        [ -z "$NETS" ] || cut_it; tested "scan/tools/wall_marks.py --selftest" "$LN --selftest" "$WF --selftest" "$LAG --selftest"; [ -z "$NETS" ] || g0 --near; had "${DO[@]}"; BROKE="";
        for L in "${TODO[@]}"; do read -r N D R S <<< "$L"; [ "$S" != - ] || S=""; [ "$D" = net ] || [ "$D" = order ] || continue; O="learnt-$N"; echo "=============================================================="
          LEFT=$((18600 - SECONDS)); [ "$LEFT" -ge 2400 ] || { echo "THIS JOB'S TIME IS UP before walk $N: the same words sent again go on with it"; break; }
          anew "$N"
          if [ "$D" = net ]; then rm -rf "$O"; LEFT=$((18600 - SECONDS)); [ "$LEFT" -le 13000 ] || LEFT=13000
            "${CUT[@]}" timeout -k 60 "$LEFT" python -I -u "$LN" run "$O" --walk "raw-$N" "pics/m1-$N" "$G" --weights "net/$NET" --five 2>&1 | stdbuf -oL cut -c1-890; C="${PIPESTATUS[0]}"
            [ "$C" != 124 ] && [ "$C" != 137 ] || { echo "OUT OF TIME on walk $N ($LEFT s, or the machine stopped it): nothing of it is kept, and it is no VOID of the rule. The same words sent again begin with it"; break; }
            { [ "$C" = 0 ] || [ "$C" = 4 ]; } && [ -s "$O/learnt.json" ] || { BROKE="$BROKE $N"; echo "THE NET DID NOT COME TO ITS END on walk $N ($C): nothing of it is kept"; rm -rf "$G" "$O"; continue; }
            python -I -c "import json, sys; d = $C2; print('THE NET ON WALK %s: %.0f min for %d windows.' % (sys.argv[2], d['took'] / 60, len(d['windows'])))" "$O/learnt.json" "$N"; R="$RUN"
            tar -cf "learnt-$R-$N.tar" "$O"; node scan/tools/tune-r2.mjs put "learnt-$R-$N.tar" && ran "$N" "$R" "$S" || exit 1; rm "learnt-$R-$N.tar"
          else depth_of "learnt-$R-$N.tar" "$N"; fi
          rm -f "order-$N.json"; timeout 1800 python -I -u "$WF" order "order-$N.json" "maps-$MADE" --walk "raw-$N" "pics/m1-$N" "$G" --learnt "$O" 2>&1 | cut -c1-890
          if [ "${PIPESTATUS[0]}" = 0 ] && [ -s "order-$N.json" ]; then ran "$N" "$R" "$S" "order-$N.json" || exit 1; else BROKE="$BROKE $N"; echo "WHETHER WALK $N IS IN ORDER IS NOT TOLD: its net's depth is kept, and the same words sent again ask that alone"; fi
          rm -rf "$G" "$O"
        done; rm -rf net; echo "=============================================================="; [ -z "$BROKE" ] || echo "NOT TO ITS END:$BROKE."
      fi
      planned; cat plan.txt; if ! grep -qE ' (net|order|void) ' plan.txt; then echo "ALL FIVE NETS HAVE RUN, $(grep -c ' pass ' plan.txt) IN ORDER. Next: five=judge, all else the same. It prints once."; exit 0; fi
      ! grep -q ' void ' plan.txt || echo "VOID WALKS ABOVE: what was wrong is mended first, then the same words with again=yes run each of them its one more time."; ! grep -qE ' (net|order) ' plan.txt || echo "NOT ALL FIVE HAVE RUN: the same words sent again go on with the rest."; exit 1
    fi
    # THE ONE PRINT
    planned; if grep -qE ' (net|order|void) ' plan.txt; then cat plan.txt; echo "not all five nets have run and been found in order, or run twice: five=net first. Nothing is judged: REFUSED"; exit 1; fi
    if [ "$(grep -c ' dead ' plan.txt)" -gt 1 ]; then cat plan.txt; echo "THE WORD (docs/TWIN-TUNING.md 6.119 (6)): THE END: two of the five or more are twice VOID. Nothing is judged or made."; echo '{"word": "THE END"}' > five-word.json; node scan/tools/tune-r2.mjs put five-word.json || exit 1; exit 0; fi
    python -I -c 'import json, sys; sys.exit(any(json.load(open(f))["judge"] != sys.argv[1] for f in sys.argv[2:]))' "$JUDGED" got/five-ran-*.json || echo "THE JUDGE IS NOT THE FILE IT WAS WHEN THE NETS RAN: what was mended in between, and which numbers were seen by then, belongs beside the word."
    if kept five-began.json; then echo "A PRINT OF THIS BEGAN BEFORE ($(python -I -c "import json, sys; d = $C2; print('run', d['run'] + ', by', 'the same judge' if d['judge'] == sys.argv[2] else 'ANOTHER JUDGE')" got/five-began.json "$JUDGED")) AND CAME TO NO WORD: which of its numbers were seen belongs beside the word."; fi
    tested "scan/tools/wall_marks.py --selftest" "scan/tools/wall_why.py --selftest" "$WF --selftest" "$LAG --selftest"; node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; had $(cut -d' ' -f1 plan.txt); A=()
    for L in "${TODO[@]}"; do read -r N D R _ <<< "$L"; anew "$N"; O=-; [ "$D" = dead ] || { O="learnt-$N"; depth_of "learnt-$R-$N.tar" "$N"; }; A+=(--walk "raw-$N" "pics/m1-$N" "$G" --learnt "$O"); done
    python -I -c 'import json, sys; json.dump(dict(run=sys.argv[1], judge=sys.argv[2]), open("five-began.json", "w"))' "$RUN" "$JUDGED" && node scan/tools/tune-r2.mjs put five-began.json || exit 1; echo "=============================================================="
    timeout 7200 python -I -u "$WF" judge "five-judge-$RUN.json" "maps-$MADE" "${A[@]}" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" --read "$READ" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "five-judge-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
    cp "five-judge-$RUN.json" five-word.json; node scan/tools/tune-r2.mjs put five-word.json && node scan/tools/tune-r2.mjs put "five-judge-$RUN.json" || exit 1; exit 0
  fi
  [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ && "$ST" =~ ^[0-9]{13}$ ]] || { echo "marks=yes made=<map> graph=<run> clean=<run> [tie=<run>] stands=<the one walk>"; exit 1; }
  [ "$ST" != 1798409126535 ] || [ -z "$COULD" ] || { echo "that walk is not read in step 0, not even counted (docs/TWIN-TUNING.md 6.118 (4) d): REFUSED, with again=yes too"; exit 1; }
  [ "$ST" != 1798409126535 ] || [ -n "$AGAIN" ] || { echo "that walk is kept for a second asking (docs/TWIN-TUNING.md 6.116 (5)): again=yes says that this is it"; exit 1; }
  if [ -n "$LEARNT$STEP0" ]; then   # THE TRIAL OF 6.118 (5) AND (6). What can stop it without a photo is asked here
    [ "$LEARNT" = yes ] && [[ "$STEP0" =~ ^[a-z0-9]{1,20}$ && "$ALONE" =~ ^[a-z0-9]{0,20}$ ]] && [ -z "$COULD" ] || { echo "learnt=yes and step0=<the run of could=yes that said GOES ON> go together, and could=yes is another run"; exit 1; }
    [ "$ST" != 1798409126535 ] || { echo "that walk is asked once by 6.118 (8), all frozen, by K1 to K3 alone and with 150 photos for V2: the judge of (6) is not that one: REFUSED, with again=yes too"; exit 1; }
    [ "$ST" = 1798666624082 ] || { echo "the trial is one walk, 1798666624082, once (docs/TWIN-TUNING.md 6.118 (5)). The older walks go through the net only after THE MAP is said: REFUSED"; exit 1; }
    if kept "learnt-word-$ST.json"; then echo "THIS WALK HAS HAD ITS WORD ($(python -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["verdict"])' "got/learnt-word-$ST.json")): one word a walk, refused"; exit 1; fi
    SECOND=""; if kept "learnt-void-$ST.json"; then SECOND=yes; echo "A run of it was VOID before. This is the one more that 6.118 (6) allows, by the same bars; what it says is the word."; fi
    # (the net has run and no word came: the judge alone is asked, of that run's depth and with the same words. So no net is run again, and no map or twin chosen anew, once a number of it may have been seen)
    ASKED="$MADE $GRAPH $CLEAN $TIE $STEP0 $PACK"; JUDGED="$(cat scan/tools/wall_marks.py scan/tools/tune_dots.py scan/tools/tune_clean.py scan/tools/tune_lag.py | sha256sum | cut -c1-64)"; RAN=""; ! kept "learnt-ran-$ST.json" || { RAN="$(python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); print(d["run"] if d["second"] == sys.argv[2] else "")' "got/learnt-ran-$ST.json" "$SECOND")" || exit 1; }
    if [ -n "$ALONE" ]; then [ "$ALONE" = "$RAN" ] || { echo "learnt=<run> is for the run whose net has run on this walk and whose judge came to no word; that is ${RAN:-none}: REFUSED"; exit 1; }
      python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); sys.exit(0 if d["asked"] == sys.argv[2] else 1)' "got/learnt-ran-$ST.json" "$ASKED" || { echo "the net's run was asked with other words (made=, graph=, clean=, tie=, step0=, or another pack): the judge is asked with those: REFUSED"; exit 1; }
      python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); sys.exit(0 if d["judge"] == sys.argv[2] else 1)' "got/learnt-ran-$ST.json" "$JUDGED" || echo "THE JUDGE IS NOT THE FILE IT WAS WHEN THE NET RAN: what was mended in between, and which numbers were seen by then, belongs beside the word."
    elif [ -n "$RAN" ]; then echo "THE NET HAS RUN ON THIS WALK (run $RAN) and its judge came to no word: learnt=$RAN in the place of learnt=yes, all else the same, asks the judge alone. The net is not run again: REFUSED"; exit 1; fi
    kept "wall-could-$STEP0.json" || { echo "no step 0 of that name is kept"; exit 1; }; JUDGE=(--learnt "learnt-$ST" --step0 "got/wall-could-$STEP0.json")
    python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); sys.exit(not (str(d.get("walk")) == sys.argv[2] and d.get("word") == "GOES ON"))' "got/wall-could-$STEP0.json" "$ST" || { echo "the step 0 named is of another walk, or did not say GOES ON: REFUSED"; exit 1; }
    if [ -z "$ALONE" ]; then   # THE CUT: a network of its own with nothing in it, the same user without a way to more rights (no sudo from inside), and none of this shell's words, so no key either. Tried here with no photo on the machine; the net runs through the very same
    cut_it; fi
  fi
  python -I scan/tools/wall_marks.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890
  if [ -n "$LEARNT" ]; then LN=scan/tools/learnt_depth.py   # the other self-tests, the weights, G0: all of it before a photo is fetched
    for T in "$LN --selftest" "scan/tools/wall_marks.py --selftest learnt" "scan/tools/tune_lag.py --selftest"; do timeout 1800 python -I $T > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "A SELF-TEST FAILED (${T##*/}): nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; done
    if [ -z "$ALONE" ]; then   # (Depth Anything 3 BASE, Apache-2.0; one revision of its makers' page, and the sum in learnt_net.py alone says whether it is the file)
    g0; fi
  fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards "m1-$ST/key-*.jpg" "m1-$ST/key-*.sem" "m1-$ST/key-*.yk" "m1-$ST/key-*.rdepth" "m1-$ST/key-*.sdepth" '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; P="pics/m1-$ST"; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1); [ -d "$P" ] && [ -n "$Y" ] || { echo "the pack named does not hold that walk's photos, or no names: nothing read"; exit 1; }; [ -f "$P/yard-kinds.json" ] || cp "$Y" "$P/"
  node scan/tools/tune-r2.mjs get got-raw "raw-$ST.tar.*" > /dev/null || exit 1; cat got-raw/raw-"$ST".tar.* | tar -xf -; rm -rf got-raw
  LAG=scan/tools/tune_lag.py; if [ -n "$COULD" ] && [ "$ST" = 1798666624082 ]; then   # (6.118 (4): VOID if wm4's 488,208 cells do not come out again. They hang on the mender wm4 had; 6.117 (10) changed it half an hour later, and this walk then has other grids. So the very file wm4 ran)
    WM4=3fa1e7956c1bfa272cb48a672d67918662d9e837; LAG=scan/tools/tune_lag_wm4.py; git fetch -q --depth 1 origin "$WM4" && git show "$WM4:scan/tools/tune_lag.py" > "$LAG" && [ -s "$LAG" ] || { echo "the mender as wm4 had it could not be fetched: nothing read, run it again"; exit 1; }; echo "(its depth put back by the mender as run wm4 had it, 3fa1e795)"; fi
  [ -z "$LEARNT" ] || echo "(its depth put back by the mender as 6.117 left it, which is what a map has: \"as it is\" in 6.118 (5). The 488,208 cells of (4) were step 0's check, by wm4's mender: here their number may be another, and that voids nothing)"
  if [ -n "$ANEW" ]; then [ -n "$LEARNT" ] || { python -I "$LAG" --selftest 2>&1 | tail -7 | cut -c1-500; [ "${PIPESTATUS[0]}" = 0 ]; } || { echo "THE MENDER'S SELF-TEST FAILED"; exit 1; }
    anew "$ST"
  else G="mend-$ST"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$ST.tar" 2>&1); then tar -xf "got-mend/mend-$ST.tar" || exit 1; elif [[ "$HAVE" != *"not kept yet: mend-$ST.tar"* ]]; then echo "its mended depth could not be fetched, which does not say that it has none: nothing read, run it again"; exit 1; else echo "no mended depth kept of it, its own asked"; G="own-$ST"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$ST"/keys-*.json "$G/"; fi; rm -rf got-mend; fi
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; echo "=============================================================="
  if [ -n "$ALONE" ]; then O="learnt-$ST"; rm -rf "$O"; node scan/tools/tune-r2.mjs get got "learnt-$ALONE.tar" > /dev/null && tar -xf "got/learnt-$ALONE.tar" && [ -s "$O/learnt.json" ] || { echo "the depth that run kept could not be had: nothing is judged, run it again"; exit 1; }; rm -f "got/learnt-$ALONE.tar"; echo "THE JUDGE ALONE, on the net's depth as run $ALONE kept it."
  elif [ -n "$LEARNT" ]; then O="learnt-$ST"; rm -rf "$O"      # (13,000 s: the early stop, after 80 windows, lets 30 s each pass, and this walk's 395 at that, with the marks before and the rule of trust after, come to some 12,500: what the rule lets go on is not ended by this. Measured: 2.4 s a window, so some 25 min)
    "${CUT[@]}" timeout -k 60 13000 python -I -u "$LN" run "$O" --walk "raw-$ST" "$P" "$G" --weights "net/$NET" 2>&1 | stdbuf -oL cut -c1-890; C="${PIPESTATUS[0]}"; rm -rf net
    [ "$C" != 124 ] && [ "$C" != 137 ] || { echo "OUT OF TIME (13,000 s, or the machine stopped it): no word, and it is no VOID of the rule"; exit 1; }
    { [ "$C" = 0 ] || [ "$C" = 4 ]; } && [ -s "$O/learnt.json" ] || { echo "THE NET DID NOT COME TO ITS END ($C): not told"; exit 1; }
    python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); print("THE NET, ITS MARKS AND ITS RULE OF TRUST: %.0f min for %d windows (6.118 (9) allowed 40)." % (d["took"] / 60, len(d["windows"])))' "$O/learnt.json"
    tar -cf "learnt-$RUN.tar" "$O"; node scan/tools/tune-r2.mjs put "learnt-$RUN.tar" || exit 1; rm "learnt-$RUN.tar"
    python -I -c 'import json, sys; json.dump(dict(zip(("run", "second", "asked", "judge"), sys.argv[2:])), open(sys.argv[1], "w"))' "learnt-ran-$ST.json" "$RUN" "$SECOND" "$ASKED" "$JUDGED" && node scan/tools/tune-r2.mjs put "learnt-ran-$ST.json" || exit 1; echo "=============================================================="
  fi
  timeout 3600 python -I -u scan/tools/wall_marks.py run "$KEPT-$RUN.json" "maps-$MADE" --walk "raw-$ST" "$P" "$G" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" $COULD "${JUDGE[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "$KEPT-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
  if [ -n "$LEARNT" ]; then K="learnt-word-$ST.json"; [ -n "$SECOND" ] || ! grep -q '"verdict": "VOID"' "$KEPT-$RUN.json" || K="learnt-void-$ST.json"; cp "$KEPT-$RUN.json" "$K"; node scan/tools/tune-r2.mjs put "$K" || exit 1; fi
  node scan/tools/tune-r2.mjs put "$KEPT-$RUN.json" || exit 1; ! grep -qE '"(verdict|word)": "(AS )?VOID"' "$KEPT-$RUN.json" || { echo "VOID: a check of the tool failed, and it is no word on the walls (its lines above say which)"; exit 1; }; exit 0
fi
if [ "$WHAT" = edges ] && [[ " $* " == *" held="* ]]; then   # where the held walls stand against the twin's (held_twin.py; docs/TWIN-TUNING.md 6.89 (9) step 1): no photo is fetched or read, nothing is drawn, and no map reads it
  GRAPH=""; ST=""; SELF=yes; for w in "$@"; do case "$w" in held=twin) ;; made=*) MADE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; stands=*) ST="${w#*=}" ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word held=twin knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ ]] || { echo "held=twin made=<map> graph=<run> clean=<run> [tie=<run>] [stands=<walk>]: the lot with a twin alone"; exit 1; }
  ONE=""; for N in ${FIVE//,/ }; do [[ ",$WALKS," != *",$N,"* ]] || ONE=yes; done; [ -n "$ONE" ] || { echo "held=twin: none of the walks named is of the lot with a twin. The first lot has none: where its walls stand is not known"; exit 1; }
  W=(); if [ -n "$ST" ]; then [[ "$ST" =~ ^[0-9]{13}$ && ",$WALKS," == *",$ST,"* ]] || { echo "stands=<one of the walks named>"; exit 1; }; W+=(--stands "$ST"); fi
  if [ -n "$SELF" ]; then python -I scan/tools/held_twin.py --selftest whole > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -3 self.txt | cut -c1-890; fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; ARGS=()
  for N in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; ARGS+=(--walk "raw-$N"); done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; echo "=============================================================="
  timeout 3600 python -I -u scan/tools/held_twin.py run "held-twin-$RUN.json" "maps-$MADE" "${ARGS[@]}" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "${W[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s "held-twin-$RUN.json" ] || { echo "NOTHING CAME OF IT: not told"; exit 1; }
  node scan/tools/tune-r2.mjs put "held-twin-$RUN.json" || exit 1; ! grep -q '"word": "VOID"' "held-twin-$RUN.json" || { echo "VOID: the check failed, and it is no word on the walls (its lines above say by which)"; exit 1; }; exit 0
fi
if [ "$WHAT" = edges ]; then   # a building's roof edge found from the walls the walks hold, whatever stands behind it (edges.py): a bench step, and no map reads it. What it fetches is what eaves above fetches, in the same way
  GRAPH=""; EV=""; ONLYA=""; FIRST=""; LOOK=""; W=(); SELF=yes; for w in "$@"; do case "$w" in made=*) MADE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; evidence=*) EV="${w#*=}" ;; lockbox=yes) LOCKBOX=--lockbox ;; true-only=yes) ONLYA=yes; W+=(--true-only) ;; look=yes) LOOK=yes; W+=(--look edgelook "$RUN") ;; look=no) ;; lot=first) FIRST=yes; W+=(--loose) ;; lens=bend|lens=longer) W+=(--lens "${w#*=}") ;; stands=*|apart=*) for N in $(echo "${w#*=}" | tr + ' '); do [[ "$N" =~ ^[0-9]{13}$ ]] || { echo "${w%%=*}=<walk>"; exit 1; }; W+=("--${w%%=*}" "$N"); done ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word this knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN$TIE$EV" =~ ^[a-z0-9]*$ ]] || { echo "made=<map> graph=<run> [true-only=yes] [stands=<walk>] [clean=<run> tie=<run>] [evidence=<score run>]"; exit 1; }
  [ -z "$ONLYA$LOOK" ] || [ "$ONLYA$LOOK" = yes ] || { echo "true-only=yes looks for no edge: no look=yes with it"; exit 1; }
  if [ -n "$ONLYA" ]; then [[ " ${W[*]} " != *" --stands "* ]] || { echo "true-only=yes is asked of the old walks alone: no stands= with it"; exit 1; }; CLEAN=""; EV=""; fi      # (step A is judged by the walks' own photos: neither the twin nor the lidar's roofs are fetched)
  # (which lot it is decides which bars and which judge; neither is left to be forgotten)
  if [ -n "$FIRST" ]; then [ -z "$CLEAN$EV" ] || { echo "lot=first has no twin: no clean= or evidence= with it"; exit 1; }; for N in ${WALKS//,/ }; do [[ ",$FIVE," != *",$N,"* ]] || { echo "lot=first, and walk $N is of the second lot"; exit 1; }; done
  elif [ -z "$ONLYA" ] && [ -z "$CLEAN" -o -z "$EV" ]; then echo "step B on the second lot wants clean=<run> and evidence=<score run>: without them rule 3 is not asked. On the first lot say lot=first"; exit 1; fi
  if [ -n "$SELF" ]; then python -I scan/tools/edges.py --selftest "$([ -n "$ONLYA" ] && echo faces || { [ -n "$LOOK" ] && echo look; } || echo quick)" > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | cut -c1-890; fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  if [ -n "$CLEAN" ]; then node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; W+=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"); fi
  if [ -n "$EV" ]; then mkdir -p told; node scan/tools/tune-r2.mjs get got "evidence-$EV.tar" > /dev/null && tar -xf "got/evidence-$EV.tar" -C told || exit 1; rm -f "got/evidence-$EV.tar"; W+=(--evidence told/grid told/evidence); fi
  if [ -z "$ONLYA" ]; then      # (the lidar's roofs by their planes, a loose check beside the lines)
    npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true; node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; rm -rf grid; node scan/tools/tune-score.mjs grid grid raw 2>&1 | cut -c1-890
    if node --max-old-space-size=6000 scan/tools/tune-roofs.mjs --alone grid rival 2>&1 | cut -c1-890 && [ -f rival/light-roofs.f32 ]; then W+=(--roofs grid rival); else echo "THE LIDAR'S ROOFS could not be made here: the lines are told without them"; fi
  fi
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
  for N in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"; ARGS+=(--walk "raw-$N" "$P"); done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1
  echo "=============================================================="
  timeout 10200 python -I -u scan/tools/edges.py run "edges-$RUN.json" "maps-$MADE" "${ARGS[@]}" "${W[@]}" $LOCKBOX 2>&1 | cut -c1-890; OK=$?; [ -f "edges-$RUN.json" ] || { echo "NOTHING CAME OF IT: this lot is NOT TOLD"; exit 1; }
  C=0; node scan/tools/tune-r2.mjs put "edges-$RUN.json" || C=1; [ -z "$LOOK" ] || [ "$OK" = 0 ] || { echo "THE LOOK DID NOT COME TO ITS END (code $OK): what is judged above stands, the losses or the drawings are not whole"; C=1; }
  if [ -n "$LOOK" ]; then for N in ${WALKS//,/ }; do F="edgelook/$N/edgelook-lines.json"; if [ -f "$F" ]; then node scan/tools/twin-r2.mjs put "$N" "$F" | sed "s/^/  walk $N: /" || C=1; else echo "  walk $N: nothing drawn, so nothing kept (the reason is told above)"; fi; done; fi; exit "$C"
fi
if [ "$WHAT" = trunks ] && [[ " $* " == *" told="* ]]; then  # (6.98 (13): what the finds of a kept run of outline=yes are, by the twin. A print; no net, no photo, no lidar)
  TOLD=""; GRAPH=""; SEEDS=""; SELF=yes; for w in "$@"; do case "$w" in told=*) TOLD="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; seeds=*) SEEDS="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; placed=*) PLACED="${w#*=}" ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word told= knows: $w (no number of the rule is one)"; exit 1 ;; esac; done
  for v in "$TOLD" "$GRAPH" "$CLEAN" "$SEEDS" "$TIE" "$PLACED"; do [[ "$v" =~ ^[a-z0-9]{1,20}$ ]] || { echo "told=<the kept run> graph=<run> clean=<run> seeds=<the run that kept the trunks> tie=<run> placed=<run>, all six"; exit 1; }; done
  [ "$GRAPH" != ln1 ] || { echo "the graph ln1 holds the walk kept for the one proof (6.98 (7) 7): refused"; exit 1; }; [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ ",$WALKS," != *",1798409126535,"* ]] || { echo "that walk is kept for the one proof: refused"; exit 1; }
  if [ -n "$SELF" ]; then python -I scan/tools/trunk_twin.py --selftest --jobs 4 > self.txt 2>&1 || { cut -c1-890 self.txt | tail -12; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; grep -E "^  (ok|BAD)|^trunk_twin" self.txt | cut -c1-890; fi
  A=("trunkoutline-$TOLD.json" "$SEEDS-cloud.npz" "$SEEDS-trunks.npz" "$CLEAN-clean.npz" "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz" "$TIE-twin-map.json" "$CLEAN-clean.json"); P=(); for W in ${WALKS//,/ }; do A+=("walk-$W-$PLACED.npz"); done
  for N in "${A[@]}"; do node scan/tools/tune-r2.mjs get got "$N" > /dev/null || { echo "ALL OF IT IS VOID: could not be fetched: $N, and no other file is read in its place"; exit 1; }; done
  for W in ${WALKS//,/ }; do rm -rf got-raw; node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null; ls got-raw/raw-"$W".tar.* > /dev/null 2>&1 || { echo "ALL OF IT IS VOID: walk $W is not packed"; exit 1; }; cat got-raw/raw-"$W".tar.* | tar -xf -; rm -rf got-raw "raw-$W/onref.json"; P+=(--walk "raw-$W" "got/walk-$W-$PLACED.npz"); done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || { echo "ALL OF IT IS VOID: the graph $GRAPH could not be had, and no other is read in its place"; exit 1; }; for W in ${WALKS//,/ }; do [ -f "raw-$W/onref.json" ] || { echo "ALL OF IT IS VOID: the graph $GRAPH does not place the walk $W"; exit 1; }; done
  F="trunktold-$RUN.json"; python -I scan/tools/trunk_twin.py run "$F" --told "got/${A[0]}" --graph "$GRAPH" --cloud "got/${A[1]}" --seeds "got/${A[2]}" --clean "got/${A[3]}" --air "got/${A[4]}" "got/${A[5]}" --tie "got/${A[6]}" "${P[@]}" --jobs 4 2>&1 | cut -c1-890; C="${PIPESTATUS[0]}"
  [ -f "$F" ] || { echo "NOTHING CAME OF IT: no word"; exit 1; }; [ "$C" = 0 ] || { echo "IT FELL ON THE WAY: no word"; exit 1; }; node scan/tools/tune-r2.mjs put "$F" || exit 1
  ! grep -q '"word": "VOID"' "$F" || { echo "ALL OF IT IS VOID: nothing is told of the finds, and it is no CLOSE IT"; exit 1; }; exit 0
fi
if [ "$WHAT" = trunks ] && [[ " $* " == *" cure="* ]]; then  # (6.98 (14), the one cure after BETWEEN: trunk_cure.py. count: the laying, the five alone find, their finds KEPT, then the count by place alone. ask: the new walk painted, and the word; only where the count kept says 8 or more)
  CURE=""; GRAPH=""; NEW=""; SELF=yes; for w in "$@"; do case "$w" in cure=count|cure=ask) CURE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; new=*) NEW="${w#*=}" ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word cure= knows: $w (cure=count or cure=ask, graph=<the laying's run> new=<the new walk>; no number of the rule is one)"; exit 1 ;; esac; done
  [[ "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$NEW" =~ ^[0-9]{13}$ && -n "$CURE" ]] || { echo "cure=count or cure=ask, with graph=<the laying's run> new=<the new walk>"; exit 1; }
  [ "$GRAPH" != ln1 ] || { echo "the graph ln1 holds the walk kept for the one proof (6.98 (7) 7): refused"; exit 1; }; [[ ",$NEW,${ASKED:-},${PACK:-}," != *",1798409126535,"* ]] || { echo "that walk is kept for the one proof: refused"; exit 1; }
  [[ ",$FIVE," != *",$NEW,"* ]] || { echo "new= is one of the five that find: refused"; exit 1; }; [ -z "${ASKED:-}" ] || [ "$ASKED" = "$FIVE" ] || { echo "the walks of cure= are the five and new=, and no other: leave walks empty"; exit 1; }
  N="trunkcure-$NEW"; F="$N-finds.json"; K="$N-count.json"; O="$N-word.json"
  # (is it kept? Only a store that says it is not there is a no: one that does not answer ends the run)
  kept() { local S; if S="$(node scan/tools/tune-r2.mjs get "$1" "$2" 2>&1)"; then return 0; fi; [[ "$S" == *"not kept yet"* ]] || { echo "the store did not answer for a kept file: nothing is asked, run it again"; exit 1; }; return 1; }
  if [ "$CURE" = count ]; then      # (one count a new walk: another laying, or another try, after its count was seen would be choosing among counts)
    if kept got "$K"; then echo "THIS WALK WAS COUNTED BEFORE ($(python3 -I -c 'import json, sys; d = json.load(open(sys.argv[1])); print(d["word"], d.get("places"), "places, graph", d["graph"])' "got/$K")): one count a walk, refused"; exit 1; fi
    if kept got-paint "paint-$NEW.npz"; then echo "VOID: the new walk was painted before it was counted: refused"; exit 1; fi
    HAVE=""; if kept . "$F"; then HAVE=yes; echo "THE FIVE'S FINDS FOR THIS WALK ARE KEPT FROM BEFORE: they serve, and nothing finds again."; fi
  else kept . "$K" && kept . "$F" || { echo "no count is kept of this walk: cure=count first; refused, and nothing is painted"; exit 1; }
    python3 -I -c 'import json, sys; d = json.load(open(sys.argv[1])); sys.exit(not (d.get("word") == "COUNTED" and d.get("places", 0) >= 8))' "$K" || { echo "the count kept of this walk does not say 8 places or more: refused, and nothing is painted"; exit 1; }
    if kept got "$O"; then echo "THIS WALK HAS HAD ITS WORD: one word a walk, refused"; exit 1; fi; fi
  kept got "graph-$GRAPH.tar" || { echo "ALL OF IT IS VOID: the laying $GRAPH kept no graph (it stood down, or was never made)"; exit 1; }; mkdir gx; tar -xf "got/graph-$GRAPH.tar" -C gx
  timeout 1200 python -I scan/tools/trunk_weights.py trunknet/seg.safetensors 2>&1 | tail -3 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "VOID: the net's weights could not be had: no photo is read"; exit 1; }
  if [ -n "$SELF" ]; then timeout 1800 python -I scan/tools/trunk_cure.py --selftest --jobs 4 > self.txt 2>&1 || { tail -8 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; cut -c1-300 self.txt; fi
  # (cure=count: of the new walk's photos the names alone leave the pack, by its list; not one of them is opened)
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; ls pack/study-pack-* > /dev/null 2>&1 || { echo "the photos' pack could not be fetched"; exit 1; }; mkdir pics; P=(); for W in ${FIVE//,/ }; do P+=("m1-$W/key-*.jpg"); done; [ "$CURE" = count ] || P+=("m1-$NEW/key-*.jpg")
  cat pack/study-pack-* | tar -xf - -C pics --wildcards "${P[@]}" 2> /dev/null || { echo "the photos' pack does not hold the photos of every walk this asks for: it is to be kept anew (S4, study: keep), and pack= is the first of that run's walks"; exit 1; }
  if [ "$CURE" = count ]; then mkdir "pics/m1-$NEW"; cat pack/study-pack-* | tar -tvf - | awk -v d="m1-$NEW/" '{ i = index($0, d); if (i && $3 > 1000) { f = substr($0, i + length(d)); if (f ~ /^key-[0-9A-Za-z_-]+\.jpg$/) print f } }' > names.txt; while read -r f; do truncate -s 1200 "pics/m1-$NEW/$f"; done < names.txt; echo "  of the new walk: $(wc -l < names.txt) photos in the pack, by name alone"; [ -s names.txt ] || { echo "ALL OF IT IS VOID: the photos' pack holds none of the new walk: S4 with study: keep first, and pack= the first of that run's walks"; exit 1; }; fi
  P=(); for W in ${FIVE//,/ }; do P+=("m1-$W/key-*.yk"); done; cat pack/study-pack-* | tar -xf - -C pics --wildcards "${P[@]}" '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1 || true); [ -n "$Y" ] || { echo "ALL OF IT IS VOID: the pack holds no list of the labeller's kinds, by which finds are told apart by name"; exit 1; }
  mkdir -p first paint; A=(--graph "$GRAPH" --graphdir gx/graph --first first); for W in ${FIVE//,/ } "$NEW"; do
    rm -rf got-raw; node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null; ls got-raw/raw-"$W".tar.* > /dev/null 2>&1 || { echo "ALL OF IT IS VOID: walk $W is not packed (task pack)"; exit 1; }; cat got-raw/raw-"$W".tar.* | tar -xf -; rm -rf got-raw; rm -f "raw-$W"/key-*.jpg; [ ! -f "raw-$W/onref.json" ] || mv "raw-$W/onref.json" "first/$W.json"      # (where it stood before the laying: trunk_cure.py left_alone)
    if [ "$W" = "$NEW" ]; then A+=(--new "raw-$W" "pics/m1-$W"); [ "$CURE" = count ] || kept paint "paint-$W.npz" || true; else A+=(--walk "raw-$W" "pics/m1-$W"); [ -f "pics/m1-$W/yard-kinds.json" ] || cp "$Y" "pics/m1-$W/"; kept paint "paint-$W.npz" || echo "  walk $W: no paint kept, so its photos are painted now"; fi; done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || { echo "ALL OF IT IS VOID: the graph $GRAPH could not be laid in"; exit 1; }; for W in ${FIVE//,/ } "$NEW"; do [ -f "raw-$W/onref.json" ] || { echo "ALL OF IT IS VOID: the graph $GRAPH does not place walk $W"; exit 1; }; done
  # (what came of a step: the tool's own end, its file, and its word. A VOID is kept under this run's name beside, and holds up nothing: the step may be run again)
  came() { [ "$2" = 0 ] && [ -f "$1" ] || { echo "IT DID NOT COME TO ITS END: no word, and nothing of it is kept"; exit 1; }; ! grep -q '"word": "VOID"' "$1" || { cp "$1" "$N-void-$RUN.json"; node scan/tools/tune-r2.mjs put "$N-void-$RUN.json"; echo "ALL OF IT IS VOID: nothing is told, and it is no STOP"; exit 1; }; node scan/tools/tune-r2.mjs put "$1" || exit 1; rm -rf got-back; node scan/tools/tune-r2.mjs get got-back "$1" > /dev/null && cmp -s "$1" "got-back/$1" || { echo "$1 did not come back from the store as it was put: the next step is not begun"; exit 1; }; }
  painted() { local W; for W in "$@"; do [ ! -f "paint/paint-$W.npz" ] || node scan/tools/tune-r2.mjs put "paint/paint-$W.npz" > /dev/null || echo "  walk $W: its paint was NOT kept, the next run paints it again"; done; }
  echo "=============================================================="
  if [ "$CURE" = count ]; then
    if [ -z "$HAVE" ]; then C=0; timeout 7200 python -I -u scan/tools/trunk_cure.py finds "$F" "${A[@]}" --paint paint --weights trunknet/seg.safetensors --jobs 4 2>&1 | cut -c1-890 | tee said.txt; C="${PIPESTATUS[0]}"; ! grep -q '([1-9][0-9]* of them now)' said.txt || painted ${FIVE//,/ }; came "$F" "$C"; echo "THE FINDS ARE KEPT, and no photo of the new walk was opened."; fi
    ! grep -q '"word": "NOT TOLD"' "$F" || { echo "NOT TOLD: too few finds, and the new walk is not counted"; exit 0; }
    timeout 1800 python -I -u scan/tools/trunk_cure.py count "$K" "${A[@]}" --finds "$F" --jobs 4 2>&1 | cut -c1-890; came "$K" "${PIPESTATUS[0]}"; exit 0
  fi
  timeout 7200 python -I -u scan/tools/trunk_cure.py ask "$O" "${A[@]}" --finds "$F" --count "$K" --paint paint --weights trunknet/seg.safetensors --jobs 4 2>&1 | cut -c1-890; C="${PIPESTATUS[0]}"; painted "$NEW"; came "$O" "$C"; exit 0
fi
if [ "$WHAT" = trunks ]; then  # does the phone's raw depth hold a tree trunk at all, asked where one is known to stand (trunk_probe.py): a bench step, and no map reads it
  GRAPH=""; TAP=""; BLIND=""; WHY=""; STRIPES=""; OUTLINE=""; RUNS=""; GATE=""; UPTO=""; LOT=""; SELF=yes; for w in "$@"; do case "$w" in graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; taps=*) TAP="${w#*=}" ;; blind=yes) BLIND=yes ;; blind=no) ;; why=yes) WHY=yes ;; why=no) ;; stripes=yes) STRIPES=yes ;; stripes=no) ;; outline=yes|outline=both) OUTLINE="${w#*=}" ;; outline=no) ;; runs=*) RUNS="${w#*=}" ;; gate=*) GATE="${w#*=}" ;; upto=gate) UPTO=gate ;; lot=first) LOT=first ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word this knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  if [ "$OUTLINE" = both ]; then  # (6.98 (5): the one word, of two lots' kept runs; no walk is read)
    [[ $# = 2 && "$RUNS" =~ ^[a-z0-9]{1,20},[a-z0-9]{1,20}$ && "${RUNS%,*}" != "${RUNS#*,}" ]] || { echo "outline=both runs=<one lot's kept run>,<the other's>, and no word more"; exit 1; }
    A="trunkoutline-${RUNS%,*}.json"; B="trunkoutline-${RUNS#*,}.json"; F="trunkoutline-both-$RUN.json"; node scan/tools/tune-r2.mjs get got "$A" "$B" > /dev/null || { echo "could not be fetched: the kept runs $RUNS"; exit 1; }
    python -I scan/tools/trunk_find.py both "$F" "got/$A" "got/$B" 2>&1 | cut -c1-890; [ -f "$F" ] || { echo "NOTHING CAME OF IT: no word"; exit 1; }
    node scan/tools/tune-r2.mjs put "$F" || exit 1; ! grep -q '"word": "VOID"' "$F" || { echo "ALL OF IT IS VOID: nothing is told, and it is no STOP"; exit 1; }; exit 0
  fi
  [ -z "$RUNS" ] || { echo "runs= is a word of outline=both"; exit 1; }; [ -z "$GATE$UPTO" ] || [ -n "$OUTLINE" ] || { echo "gate= and upto= are words of outline=yes"; exit 1; }; [ -z "$STRIPES" ] || [ -z "$OUTLINE" ] || { echo "stripes=yes and outline=yes are two looks: one a run"; exit 1; }
  PIC="$STRIPES$OUTLINE"; LOOK="${STRIPES:+stripes=yes}${OUTLINE:+outline=yes}"      # (the two looks by the photos alone: both want the same files)
  if [ -n "$PIC" ]; then          # (6.86, 6.98: by the photos alone; the twin is wanted where there is one. It is only told beside, or asks gate two's question)
    [ -z "$BLIND$WHY" ] || { echo "$LOOK is a look of its own: no blind= and no why= with it"; exit 1; }
    if [ "$LOT" = first ]; then [ -z "$CLEAN" ] || { echo "lot=first has no twin: no clean= with it"; exit 1; }; [ -n "${ASKED:-}" ] || { echo "lot=first wants its walks named in walks"; exit 1; }; for W in ${FIVE//,/ }; do [[ ",$WALKS," != *",$W,"* ]] || { echo "lot=first and a walk of the second lot: refused"; exit 1; }; done
    else [ -n "$CLEAN" ] || { echo "$LOOK wants clean=<run> [tie=<run>], or lot=first"; exit 1; }; fi
  else [ -z "$LOT" ] || { echo "lot=first is a word of stripes=yes and of outline=yes"; exit 1; }; fi
  if [ -n "$OUTLINE" ]; then      # (gate= is read only where nothing of the lot's own can ask gate two's question)
    [[ "$GATE" =~ ^[a-z0-9]{0,20}$ && "$GATE" != "$RUN" ]] || { echo "gate=<the other lot's kept run>, and this one named otherwise"; exit 1; }; [ -z "$GATE" ] || [ "$LOT" = first ] || { echo "gate= is for the lot with no known uprights: lot=first"; exit 1; }
    [ "$GRAPH" != ln1 ] || { echo "the graph ln1 holds the walk kept for the one proof (6.98 (7) 6): refused"; exit 1; }
    if [ "$LOT" = first ]; then      # (gate two is ONE question of two sets, the owner's taps and the twin's: it stops only if both fail, so both are asked in one run, the twin's lot's; and no finder runs before it is read)
      [ -z "$TAP" ] || { echo "taps= goes with the run that has the twin (clean=): gate two stops only when both fail, so both are asked in one run"; exit 1; }; [ -n "$GATE$UPTO" ] || { echo "lot=first outline=yes wants gate=<the other lot's kept run>, or upto=gate: no finder runs before gate two is read"; exit 1; }
      [[ ",$FIVE," != *",$PACK,"* ]] || { echo "lot=first, and pack names the second lot's photos: refused"; exit 1; }
    else [ -n "$TAP" ] || { echo "outline=yes with clean= wants taps=<the walk whose trunks the owner tapped>: gate two stops only when the taps and the twin's both fail"; exit 1; }; fi
  fi
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "${CLEAN:-$LOT}" =~ ^[a-z0-9]{1,20}$ && "${TIE:-$LOT}" =~ ^[a-z0-9]{1,20}$ && "$TAP" =~ ^([0-9]{13})?$ ]] || { echo "graph=<run> clean=<run> [tie=<run>] [taps=<walk> | blind=yes [why=yes [taps=<walk>]] | stripes=yes [taps=<walk>] [lot=first, without clean=] | outline=yes taps=<walk> (or lot=first gate=<run>, without clean=)]; or outline=both runs=<a>,<b>"; exit 1; }; [ -z "$WHY" ] || [ -n "$BLIND" ] || { echo "why=yes asks where the blind look loses them: blind=yes with it"; exit 1; }; [ -z "$BLIND" ] || [ -z "$TAP" ] || [ -n "$WHY" ] || { echo "blind=yes asks where nobody tapped: no taps= with it, but beside why=yes"; exit 1; }; TOOL=trunk_probe; [ -z "$BLIND" ] || TOOL=trunk_blind; [ -z "$STRIPES" ] || TOOL=trunk_stripes; [ -z "$OUTLINE" ] || TOOL=trunk_find
  [[ ",$WALKS,$TAP," != *",1798409126535,"* ]] || { echo "walk 1798409126535 is kept for the one proof: refused"; exit 1; }; [[ ",$WALKS," != *",$TAP,"* ]] || { echo "taps= names a walk that is among the lot's own"; exit 1; }
  LONG=0; if [ -n "$OUTLINE" ]; then LONG=5400      # (what may fail in a minute, before the half hour of made-up woods: the other lot's run, the twin, the graph, and the net's numbers)
    [ -z "$GATE" ] || node scan/tools/tune-r2.mjs get got "trunkoutline-$GATE.json" > /dev/null || { echo "could not be fetched: the kept run $GATE, whose gate two was to be read"; exit 1; }
    [ -z "$CLEAN" ] || node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || { echo "could not be fetched: the clean twin $CLEAN or its tie $TIE"; exit 1; }; node scan/tools/tune-r2.mjs get got "graph-$GRAPH.tar" > /dev/null || { echo "could not be fetched: the graph $GRAPH"; exit 1; }
    timeout 1200 python -I scan/tools/trunk_weights.py trunknet/seg.safetensors 2>&1 | tail -3 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "VOID: the net's weights could not be had: no photo is read"; exit 1; }
  fi
  if [ -n "$SELF" ]; then for T in "$TOOL" ${WHY:+trunk_why}; do timeout "$LONG" python -I "scan/tools/$T.py" --selftest ${PIC:+--jobs 4} > self.txt 2>&1 || { tail -n "${OUTLINE:+8}${STRIPES:+1}5" self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -n "${OUTLINE:+8}${STRIPES:+1}1" self.txt | cut -c1-890; done; fi      # (with stripes= and outline= every wood is told, pass or fail: how near each stands to what is asked of it; a time of 0 is none)
  [ -z "$CLEAN" ] || node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || { echo "could not be fetched: the clean twin $CLEAN or its tie $TIE"; exit 1; }
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1 || { echo "the photos' pack could not be fetched"; exit 1; }; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' || { echo "the photos' pack could not be opened"; exit 1; }; [ -z "$BLIND$PIC" ] || cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.yk' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1 || true)      # (the pictures are not looked at: photo_ties.py reads the keys of those that are there)
  for W in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null && cat got-raw/raw-$W.tar.* | tar -xf - || { echo "walk $W as the phone sent it could not be fetched"; exit 1; }; rm -rf got-raw "raw-$W/onref.json"      # (its laying is to be the graph's, and no older one)
    G="mend-$W"; if [ -n "$OUTLINE" ]; then G="-"; elif node scan/tools/tune-r2.mjs get got-mend "mend-$W.tar" > /dev/null; then tar -xf "got-mend/mend-$W.tar"; else G="-"; echo "  $W: no mended depth"; fi; rm -rf got-mend
    P="pics/m1-$W"; [ -d "$P" ] || P="raw-$W"; ARGS+=(--walk "raw-$W" "$P" "$G")
  done
  if [ -n "$BLIND$PIC" ] && [ -n "$Y" ]; then for W in ${WALKS//,/ }; do P="pics/m1-$W"; [ -d "$P" ] || P="raw-$W"; [ -f "$P/yard-kinds.json" ] || cp "$Y" "$P/"; done; fi
  bash scan/tools/tune-graph-in.sh "$GRAPH" . || { echo "the graph $GRAPH could not be laid in"; exit 1; }; for W in ${WALKS//,/ }; do [ -f "raw-$W/onref.json" ] || { [ -n "$PIC" ] && echo "  walk $W: the graph $GRAPH has no place for it, so none of its photos is used"; } || { echo "walk $W is not in the graph $GRAPH: refused"; exit 1; }; done
  # (the walk whose trunks the owner tapped is in no pack: as the phone sent it, and its old grids put into their pictures' own frame here, once; with why= its names too, and then its grids once more, for the phone's own names are moved with them: that is not kept)
  tapped() {
    if node scan/tools/twin-r2.mjs parts "$TAP" "raw-$TAP" meta.json live.json start.json view.json onref.json owner-trunks.json 'cloud-*' 'labels-*' 'weak-*' 'weaklabels-*' 'track-*' 'keys-*' 'near-*' 'feet-*' 'pts-*' 'key-*.rdepth' 'key-*.sdepth' 'key-*.depth' 'key-*.jpg' ${WHY:+'key-*.sem' 'key-*.yk' yard-kinds.json} 2>&1 | tail -1; then
      echo "  $TAP: $(find "raw-$TAP" -name 'key-*.rdepth' | wc -l) raw depth grids, $(find "raw-$TAP" -name 'key-*.jpg' | wc -l) photos"
      [ -z "$OUTLINE" ] || return 0      # (6.98 reads no depth: nothing is mended for it, nothing of it kept)
      if [ -z "$(find "raw-$TAP" -name 'key-*.sem' -print -quit)" ] && node scan/tools/tune-r2.mjs get got-mend "mend-$TAP.tar" > /dev/null; then tar -xf "got-mend/mend-$TAP.tar"; echo "  $TAP: its mended depth is kept from before"
      else
        python -I scan/tools/tune_lag.py "raw-$TAP" "raw-$TAP" "lag-$TAP.npz" --mend "mend-$TAP" 2>&1 | cut -c1-890
        if [ -f "lag-$TAP.npz" ] && [ -d "mend-$TAP" ]; then if [ -f "raw-$TAP/refused.txt" ]; then echo "  $TAP: the store refused some of its parts: used, and not kept"; elif [ -n "$WHY" ]; then echo "  $TAP: mended for this run alone, not kept"; else tar -cf "mend-$TAP.tar" "mend-$TAP"; node scan/tools/tune-r2.mjs put "lag-$TAP.npz" "mend-$TAP.tar"; fi; fi
      fi; rm -rf got-mend
    fi
    G="mend-$TAP"; [ -d "$G" ] || { G="-"; echo "  $TAP: no mended depth"; }
    [ -z "$WHY" ] || [ -f "raw-$TAP/yard-kinds.json" ] || echo "  $TAP: no list of the yard labeller's kinds is beside it, so its names (if any) are not read by another walk's list: the phone's own are used"
  }
  if [ -n "$BLIND" ]; then      # (6.83, step 2: each walk by itself, then each find asked of the others; why=yes: and at which step the known ones are lost)
    MORE=(); if [ -n "$WHY" ]; then MORE=(--why "trunkwhy-$RUN.json"); if [ -n "$TAP" ]; then tapped; MORE+=(--tapped "raw-$TAP" "raw-$TAP" "$G"); fi; fi
    echo "=============================================================="
    timeout 9000 python -I -u scan/tools/trunk_blind.py run "trunkblind-$RUN.json" "${ARGS[@]}" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" --draw edgelook "$RUN" ${MORE[@]+"${MORE[@]}"} 2>&1 | cut -c1-890; [ -f "trunkblind-$RUN.json" ] || { echo "NOTHING CAME OF IT: VOID, and no STOP"; exit 1; }; C=0      # (the file is there as soon as the three bars have their word)
    grep -q '"whole": true' "trunkblind-$RUN.json" || { echo "IT DID NOT COME TO ITS END: the word of the three bars above stands; what is told or drawn after it is not whole, and whether trunks.py does as well may not be told"; C=1; }
    if [ -n "$WHY" ]; then { [ -f "trunkwhy-$RUN.json" ] && node scan/tools/tune-r2.mjs put "trunkwhy-$RUN.json" && grep -q '"whole": true' "trunkwhy-$RUN.json"; } || { echo "WHERE THEY ARE LOST was not told whole: the word above stands"; C=1; }; fi
    node scan/tools/tune-r2.mjs put "trunkblind-$RUN.json" || C=1; for W in ${WALKS//,/ }; do F="edgelook/$W/edgelook-trunks.json"; if [ -f "$F" ]; then node scan/tools/twin-r2.mjs put "$W" "$F" | sed "s/^/  walk $W: /" || C=1; else echo "  walk $W: nothing drawn"; fi; done
    ! grep -q '"word": "VOID"' "trunkblind-$RUN.json" || { echo "ALL OF IT IS VOID: nothing was asked, and it is no STOP"; exit 1; }; exit "$C"
  fi
  if [ -n "$STRIPES" ]; then      # (6.86: a walk's grids are only asked beside, so one without them is as good as any)
    [ -z "$CLEAN" ] || ARGS+=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"); if [ -n "$TAP" ]; then tapped; ARGS+=(--tapped "raw-$TAP" "raw-$TAP"); fi; F="trunkstripes-$RUN.json"
    echo "=============================================================="
    timeout 9000 python -I -u scan/tools/trunk_stripes.py run "$F" "${ARGS[@]}" --draw edgelook "$RUN" --jobs 4 2>&1 | cut -c1-890; [ -f "$F" ] || { echo "NOTHING CAME OF IT: VOID, and no STOP"; exit 1; }; C=0      # (the file is there as soon as the rule has its word)
    grep -q '"whole": true' "$F" || { echo "IT DID NOT COME TO ITS END: the word, if it stands above, stands; what is told or drawn beside it is not whole"; C=1; }
    node scan/tools/tune-r2.mjs put "$F" || C=1; for W in ${WALKS//,/ }; do D="edgelook/$W/edgelook-trunks.json"; if [ -f "$D" ]; then node scan/tools/twin-r2.mjs put "$W" "$D" | sed "s/^/  walk $W: /" || C=1; else echo "  walk $W: nothing drawn"; fi; done
    ! grep -q '"word": "VOID"' "$F" || { echo "ALL OF IT IS VOID: nothing was asked, and it is no STOP"; exit 1; }; exit "$C"
  fi
  if [ -n "$OUTLINE" ]; then      # (6.98, one lot: painted, gate two, the finder, each walk left out; its word is told of both lots together, by outline=both)
    [ -z "$CLEAN" ] || ARGS+=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"); [ -z "$GATE" ] || ARGS+=(--gate "got/trunkoutline-$GATE.json"); [ -z "$UPTO" ] || ARGS+=(--upto gate); F="trunkoutline-$RUN.json"; mkdir -p paint
    if [ -n "$TAP" ]; then tapped; [ -s "raw-$TAP/owner-trunks.json" ] && [ ! -f "raw-$TAP/refused.txt" ] || { echo "walk $TAP, whose trunks the owner tapped, could not be fetched whole: nothing asked, run it again"; exit 1; }; [ -n "$(find "raw-$TAP" -name 'key-*.jpg' -size +1k -print -quit)" ] || { echo "walk $TAP has its taps here and none of its photos: gate two cannot be asked, and nothing is read"; exit 1; }; ARGS+=(--tapped "raw-$TAP" "raw-$TAP"); fi
    for W in ${WALKS//,/ } $TAP; do node scan/tools/tune-r2.mjs get paint "paint-$W.npz" > /dev/null || echo "  walk $W: no paint kept, so its photos are painted now"; done
    echo "=============================================================="
    timeout 9000 python -I -u scan/tools/trunk_find.py run "$F" "${ARGS[@]}" --graph "$GRAPH" --weights trunknet/seg.safetensors --paint paint --draw edgelook "$RUN" --jobs 4 2>&1 | cut -c1-890; C=0
    for P in paint/paint-*.npz; do [ ! -f "$P" ] || node scan/tools/tune-r2.mjs put "$P" > /dev/null || { echo "  $(basename "$P" .npz | sed 's/paint-/walk /'): its paint was NOT kept, the next run paints it again"; C=1; }; done      # (first of all, and whatever came of the run: the paint of the walks done is there for the next)
    [ -f "$F" ] || { echo "NOTHING CAME OF IT: VOID, and no STOP"; exit 1; }; node scan/tools/tune-r2.mjs put "$F" || C=1
    read -r WORD WHOLE < <(python -I -c 'import json, sys; d = json.load(open(sys.argv[1])); print("CUT" if d["word"] == "VOID" and not d.get("why") else d["word"].split()[0], d["whole"])' "$F") || true      # (the file says VOID from its first writing until the lot is judged: with no reason beside it, the run was cut off)
    case "${WORD:-CUT}" in CUT) echo "IT DID NOT COME TO ITS END: this lot is not judged. Nothing is told, and it is no STOP"; exit 1 ;; VOID) echo "ALL OF IT IS VOID: nothing is told, and it is no STOP"; exit 1 ;; esac
    [ "${WHOLE:-}" = True ] || { echo "IT DID NOT COME TO ITS END: this lot is judged as it stands above, and what is drawn is not whole"; C=1; }
    if [ "$WORD" = JUDGED ]; then for W in ${WALKS//,/ }; do D="edgelook/$W/edgelook-trunks.json"; if [ -f "$D" ]; then node scan/tools/twin-r2.mjs put "$W" "$D" | sed "s/^/  walk $W: /" || C=1; else echo "  walk $W: nothing drawn"; fi; done; fi; exit "$C"
  fi
  if [ -n "$TAP" ]; then tapped; ARGS+=(--tapped "raw-$TAP" "raw-$TAP" "$G"); fi
  echo "=============================================================="
  timeout 5400 python -I -u scan/tools/trunk_probe.py run "trunkprobe-$RUN.json" "${ARGS[@]}" --twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" 2>&1 | cut -c1-890; [ -f "trunkprobe-$RUN.json" ] || { echo "NOTHING CAME OF IT: VOID, and no STOP"; exit 1; }
  node scan/tools/tune-r2.mjs put "trunkprobe-$RUN.json"; ! grep -q '"word": "VOID"' "trunkprobe-$RUN.json" || { echo "ALL OF IT IS VOID: nothing was asked, and it is no STOP"; exit 1; }; exit 0
fi
if [ "$WHAT" = undersides ]; then   # a roof's edge from the phone's own depth, seen from below (eave_edges.py; docs/TWIN-TUNING.md 6.84, its frozen rule; carry=yes: eave_carry.py, 6.85): a bench step, and no map reads it. The map, the lidar's roofs and the twin as edges above fetches them, the mended depth as photos does
  KIND=undersides; TOOL=eave_edges.py; CARRY=""; WHY=""; LIVE=""; MISS=""; ALL=""; SHOW=""; LOCK=""; COUNT=""; POOL=""; POOLALL=""; REP=""; WITH=""; PUTBY=""; WRONG=""; REST=(); for w in "$@"; do if [ "$w" = carry=yes ]; then KIND=eave-carry; TOOL=eave_carry.py; CARRY=carry; elif [[ "$w" == why=* ]]; then WHY="${w#*=}"; [[ "$WHY" =~ ^[a-z0-9]{1,20}$ ]] || { echo "why=<a kept run of carry=yes>"; exit 1; }; elif [[ "$w" == live=* ]]; then LIVE="${w#*=}"; [[ "$LIVE" =~ ^[a-z0-9]{1,20}$ ]] || { echo "live=<a kept run of carry=yes>"; exit 1; }; elif [[ "$w" == missed=* ]]; then MISS="${w#*=}"; [[ "$MISS" =~ ^[a-z0-9]{1,20}$ ]] || { echo "missed=<a kept run of carry=yes>"; exit 1; }; elif [[ "$w" == together=* ]]; then ALL="${w#*=}"; [[ "$ALL" =~ ^[a-z0-9]{1,20}[+][a-z0-9]{1,20}[+][a-z0-9]{1,20}$ ]] || { echo "together=<run>+<run>+<run>, kept runs of missed="; exit 1; }; elif [ "$w" = count=yes ]; then COUNT=yes; elif [ "$w" = pooled=yes ]; then POOL=yes; elif [[ "$w" == pooledtogether=* ]]; then POOLALL="${w#*=}"; [[ "$POOLALL" =~ ^[a-z0-9]{1,20}[+][a-z0-9]{1,20}[+][a-z0-9]{1,20}$ ]] || { echo "pooledtogether=<run>+<run>+<run>, kept runs of missed= pooled=yes"; exit 1; }; elif [[ "$w" == show=* ]]; then SHOW="${w#*=}"; [[ "$SHOW" =~ ^([1-9]|[1-3][0-9]|40)$ ]] || { echo "show=<1 to 40>: photos, and the whole batch has no more than 40"; exit 1; }; elif [[ "$w" == locked=* ]]; then LOCK="${w#*=}"; [ "$LOCK" = try ] || [[ "$LOCK" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20}){0,2}$ ]] || { echo "locked=<run>+<run>+<run>, kept runs of show="; exit 1; }; elif [[ "$w" == replays=* ]]; then REP="${w#*=}"; [[ "$REP" =~ ^[0-9]{13}(:[0-9]{13})?([+][0-9]{13}(:[0-9]{13})?)?$ ]] || { echo "replays=<replay>:<its capture>[+<replay>:<its capture>]"; exit 1; }; elif [[ "$w" == with=* ]]; then WITH="${w#*=}"; [[ "$WITH" =~ ^[a-z0-9]{1,20}$ ]] || { echo "with=<a kept run of carry=yes>"; exit 1; }; elif [[ "$w" == placed=* ]]; then PUTBY="${w#*=}"; [[ "$PUTBY" =~ ^[a-z0-9]{1,20}$ ]] || { echo "placed=<the run that put the replays on the map, kept as graph-<run>.tar>"; exit 1; }; elif [[ "$w" == wrong=* ]]; then WRONG="${w#*=}"; [[ "$WRONG" =~ ^(none|[0-9]{1,2}([+][0-9]{1,2}){0,3})$ ]] || { echo "wrong=<none | the new walk's stretches called WRONG WALL, as 11+14>"; exit 1; }; else REST+=("$w"); fi; done; set -- "${REST[@]}"; LOOK="edgelook-${CARRY:-undersides}.json"      # (carry=yes: 6.85's tool in the place of 6.84's, with the same files, words and drawing)
  if [ -n "$WHY" ]; then             # (why=<run>: 6.85 (14)'s questions of that run, with its own words; its file is what the search is held against, and is not written)
    { [ -n "$CARRY" ] && [[ "$*" != *draw=* ]]; } || { echo "why=<run> goes with carry=yes and that run's own words, and not with draw="; exit 1; }; node scan/tools/tune-r2.mjs get got-why "eave-carry-$WHY.json" || { echo "no such run is kept: eave-carry-$WHY.json"; exit 1; }; KIND=eave-why; TOOL=eave_why.py
  fi
  if [ -n "$LIVE" ]; then            # (live=<run>: 6.87 (8)'s second row: the map's own step, `live`, on that run's own files, held against what the run kept, foot for foot; nothing is kept or drawn, and no map is touched)
    { [ -n "$CARRY" ] && [ -z "$WHY" ] && [[ "$*" != *draw=* ]]; } || { echo "live=<run> goes with carry=yes and that run's own words, and with neither why= nor draw="; exit 1; }; python -I scan/tools/eave_same.py --selftest && node scan/tools/tune-r2.mjs get got-live "eave-carry-$LIVE.json" || { echo "no such run is kept: eave-carry-$LIVE.json"; exit 1; }
  fi
  if [ -n "$LOCK" ]; then            # (locked=: what three runs of show= kept, in one file that only the key's other half opens. Nothing else is ever put in locked/, and the pictures are gone from here before it ends)
    [ -n "$CARRY" ] && [ -z "$WHY$LIVE$MISS$ALL$SHOW$COUNT$POOL$POOLALL" ] && [ $# = 0 ] || { echo "locked=<run>+<run>+<run> goes with carry=yes and nothing else"; exit 1; }; rm -rf locked got
    if [ "$LOCK" = try ]; then mkdir locked; echo "no picture is in this" | openssl cms -encrypt -binary -aes-256-gcm -outform DER -recip scan/tools/look-cert.pem -out locked/batch.cms && [ -s locked/batch.cms ] || { rm -rf locked; echo "THE LOCK FAILED"; exit 1; }; echo "A LINE OF TEXT IS LOCKED, no picture: only to see that such a file comes through, opens and can be deleted."; exit 0; fi
    python -I scan/tools/eave_show.py --selftest pack > self.txt 2>&1 || { tail -1 self.txt | cut -c1-300; echo "THE SELF-TEST FAILED: nothing is read or locked"; exit 1; }
    F=(); for D in ${LOCK//+/ }; do F+=("got/eave-show-$D.tar"); done; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" || { echo "not all of them are kept: $LOCK"; rm -rf got; exit 1; }
    python -I scan/tools/eave_show.py pack "${F[@]}" scan/tools/look-cert.pem locked/batch.cms 2>&1 | cut -c1-890; C="${PIPESTATUS[0]}"; rm -rf got; [ "$C" = 0 ] && [ -s locked/batch.cms ] || { rm -rf locked; echo "NOTHING IS LOCKED, and nothing is handed on"; exit 1; }; exit 0
  fi
  if [ -n "$SHOW" ]; then            # (show=<n>: the photos of the feet that run still misses)
    [ -n "$MISS" ] && [[ "$*" != *draw=* ]] || { echo "show=<n> goes with missed=<run> and that run's own words, and not with draw="; exit 1; }
  fi
  if [ -n "$POOLALL" ]; then         # (pooledtogether=: 6.89 (5)'s word for the three, from what each kept)
    [ -n "$CARRY" ] && [ -z "$WHY$LIVE$MISS$SHOW$ALL$POOL$COUNT" ] && [ $# = 0 ] || { echo "pooledtogether=<run>+<run>+<run> goes with carry=yes and nothing else"; exit 1; }; F=(); for D in ${POOLALL//+/ }; do F+=("got/eave-pooled-$D.json"); done; rm -rf got; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" || { echo "not all three are kept: $POOLALL"; exit 1; }; python -I scan/tools/eave_pooled.py three "${F[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  if [ -n "$POOL" ]; then            # (pooled=yes: docs/TWIN-TUNING.md 6.89, on the same feet as missed=<run>)
    [ -n "$MISS" ] && [ -z "$SHOW$ALL" ] && [[ "$*" != *draw=* ]] || { echo "pooled=yes goes with missed=<run> and that run's own words, and with neither show= nor draw="; exit 1; }
  fi
  if [ -n "$COUNT" ]; then           # (count=yes: 6.89 (8), of a kept run's own feet still missed; with together= the three kept files of it and their one word)
    { [ -n "$CARRY" ] && [ -z "$WHY$LIVE$SHOW$POOL" ] && [ -n "$MISS$ALL" ] && [[ "$*" != *draw=* ]]; } || { echo "count=yes goes with carry=yes, missed=<run> and that run's own words, or with carry=yes together=<run>+<run>+<run>; and not with why=, live=, show= or draw="; exit 1; }
  fi
  if [ -n "$ALL" ]; then             # (together=: 6.88 (8)'s word for the three runs, from what each kept; nothing is searched, kept or drawn)
    [ -n "$CARRY" ] && [ -z "$WHY$LIVE$MISS" ] && [ $# = 0 ] || { echo "together=<run>+<run>+<run> goes with carry=yes and nothing else"; exit 1; }; THREE=missed; [ -z "$COUNT" ] || THREE=count; F=(); for D in ${ALL//+/ }; do F+=("got/eave-$THREE-$D.json"); done; rm -rf got; node scan/tools/tune-r2.mjs get got "${F[@]#got/}" || { echo "not all three are kept: $ALL"; exit 1; }; python -I "scan/tools/eave_$THREE.py" three "${F[@]}" 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  if [ -n "$MISS" ]; then            # (missed=<run>: 6.88, with that run's own words; its file is what the search is held against, and is not written. missed=yes draw=<run>: only the drawing of a kept one)
    [ -n "$CARRY" ] && [ -z "$WHY$LIVE" ] || { echo "missed=<run> goes with carry=yes and that run's own words, and with neither why= nor live="; exit 1; }; KIND=eave-missed; TOOL=eave_missed.py; LOOK=edgelook-missed.json; [ -z "$POOL" ] || { KIND=eave-pooled; TOOL=eave_pooled.py; }
    [[ "$*" == *draw=* ]] || node scan/tools/tune-r2.mjs get got-why "eave-carry-$MISS.json" || { echo "no such run is kept: eave-carry-$MISS.json"; exit 1; }
    [ -z "$COUNT" ] || { KIND=eave-count; TOOL=eave_count.py; }
  fi
  if [ -n "$REP" ]; then             # (replays=: 6.92 (5), what two more walks add. with=<run>: the six walks' own run, whose words these are and whose edges must come out again first; placed=<run>: who put the replays on the map. Nothing is drawn)
    [ -n "$CARRY" ] && [ -n "$WITH" ] && [ -n "$PUTBY" ] && [ -z "$WHY$LIVE$MISS$ALL$SHOW$COUNT$POOL$POOLALL" ] && [[ "$*" != *draw=* && "$*" == *stands=* && "$*" != *lot=first* ]] || { echo "replays=<replay>:<capture>[+..] goes with carry=yes, with=<run>, that run's own words (stands= among them) and placed=<run>, and with none of why=, live=, missed=, together=, count=, pooled=, show=, draw="; exit 1; }
    node scan/tools/tune-r2.mjs get got-why "eave-carry-$WITH.json" || { echo "no such run is kept: eave-carry-$WITH.json"; exit 1; }; KIND=eave-replays; TOOL=eave_replays.py
  elif [ -n "$WITH$PUTBY$WRONG" ]; then echo "with=, placed= and wrong= go with replays="; exit 1; fi
  drawn() { [ -z "${VP_BENCH:-}" ] || { echo "A BENCH PRINT (vp..): nothing is drawn beside a walk's photos."; PUT=0; return 0; }      # <kept file> <the walks whose drawing is put; empty: all of it>: what it holds, on the walks' own photos; private, beside them. PUT: how many were
    rm -rf edgelook-under; timeout 900 python -I scan/tools/eave_look.py draw "$1" edgelook-under 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || { echo "THE DRAWING FAILED: nothing was put beside the photos"; return 1; }
    local C=0 F N; PUT=0; for F in edgelook-under/*/"$LOOK"; do [ -f "$F" ] || continue; N=$(basename "$(dirname "$F")"); [[ -z "$2" || ",$2," == *",$N,"* ]] || { echo "  walk $N: drawn and not put: it was not asked by name, and what is there stays"; continue; }; PUT=$((PUT + 1)); node scan/tools/twin-r2.mjs put "$N" "$F" 2>&1 | sed "s/^/  walk $N: /"; [ "${PIPESTATUS[0]}" = 0 ] || C=1; done; [ "$C" = 0 ] || echo "NOT EVERY DRAWING WAS KEPT: undersides draw=<run> puts them again (with carry=yes for a run of it, and missed=yes for one of that)"; return "$C"
  }
  if [[ "$*" == *draw=* ]]; then
    [[ "$*" =~ ^draw=([a-z0-9]{1,20})$ ]] || { echo "draw=<run> stands alone: it draws what that run kept, and nothing else"; exit 1; }; D="${BASH_REMATCH[1]}"
    rm -rf got; node scan/tools/tune-r2.mjs get got "$KIND-$D.json" || exit 1; drawn "got/$KIND-$D.json" "${ASKED:-}" || exit 1; [ "$PUT" -gt 0 ] || { echo "NOTHING WAS PUT: run $D holds no asked photo of these walks"; exit 1; }; exit 0
  fi
  GRAPH=""; W=(); SELF=yes; FIRST=""; ST=""; for w in "$@"; do case "$w" in made=*) MADE="${w#*=}" ;; graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; lot=first) FIRST=yes; W+=(--first) ;; stands=*) ST="${w#*=}" ;; selftest=yes) SELF=yes ;; selftest=no) SELF="" ;; *) echo "not a word this knows: $w (no number of the rule is one)"; exit 1 ;; esac; done; TIE="${TIE:-$CLEAN}"
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ && "$GRAPH" =~ ^[a-z0-9]{1,20}$ && "$CLEAN$TIE" =~ ^[a-z0-9]*$ ]] || { echo "made=<map> graph=<run> [clean=<run> tie=<run>] [lot=first] [stands=<walk>]"; exit 1; }
  if [ -n "$ST" ]; then [[ "$ST" =~ ^[0-9]{13}$ && ",$WALKS," == *",$ST,"* ]] || { echo "stands=<one of the walks named>"; exit 1; }; W+=(--stands "$ST"); fi
  # (which lot it is decides the bars and whether the twin judges; neither is left to be forgotten)
  if [ -n "$FIRST" ]; then [ -z "$CLEAN" ] || { echo "lot=first has no twin: no clean= with it"; exit 1; }; for N in ${WALKS//,/ }; do [[ ",$FIVE," != *",$N,"* ]] || { echo "lot=first, and walk $N is of the second lot"; exit 1; }; done
  elif [ -z "$CLEAN" ]; then echo "the second lot wants clean=<run>: its gutters judge the place. On the first lot say lot=first"; exit 1; fi
  if [ -n "$SELF" ]; then python -I "scan/tools/$TOOL" --selftest ${POOL:+whole}${COUNT:+whole} > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -"$([ -n "$WHY" ] && echo 4 || { [ -n "$MISS" ] && echo 12; } || { [ -n "$CARRY" ] && echo 9; } || echo 2)" self.txt | cut -c1-890; [ -z "$SHOW" ] || python -I scan/tools/eave_show.py --selftest > self.txt 2>&1 || { tail -1 self.txt | cut -c1-300; echo "THE SELF-TEST OF show= FAILED: nothing read"; exit 1; }; fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" && [ -f "maps-$MADE/structures.json" ] && [ -f "maps-$MADE/lidar-built.json" ] || { echo "not made yet, or without its walls: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  if [ -n "$CLEAN" ]; then node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; W+=(--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"); fi
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true; node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; rm -rf grid; node scan/tools/tune-score.mjs grid grid raw 2>&1 | cut -c1-890      # (the lidar's roofs by their planes: a loose check beside the edges)
  if node --max-old-space-size=6000 scan/tools/tune-roofs.mjs --alone grid rival 2>&1 | cut -c1-890 && [ -f rival/light-roofs.f32 ]; then W+=(--roofs grid rival); else echo "THE LIDAR'S ROOFS could not be made here: the edges are told without them"; fi
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; mkdir -p pics; cat pack/study-pack-* | tar -xf - -C pics --wildcards '*/key-*.jpg' '*/key-*.sem' '*/key-*.yk' '*/key-*.rdepth' '*/yard-kinds.json' 2> /dev/null || true; rm -rf pack; ARGS=(); Y=$(ls pics/*/yard-kinds.json 2> /dev/null | head -1)
  for N in ${WALKS//,/ }; do
    node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null || exit 1; cat got-raw/raw-$N.tar.* | tar -xf -; rm -rf got-raw; P="pics/m1-$N"; [ -d "$P" ] || P="raw-$N"; [ -n "$Y" ] && [ ! -f "$P/yard-kinds.json" ] && cp "$Y" "$P/"
    # (no mended depth kept: the grids as the phone sent them, beside its keys. A new app's keys say they are in their picture's frame; an old walk's do not, and it is VOID)
    G="mend-$N"; if HAVE=$(node scan/tools/tune-r2.mjs get got-mend "mend-$N.tar" 2>&1); then tar -xf "got-mend/mend-$N.tar" || exit 1; elif [[ "$HAVE" != *"not kept yet: mend-$N.tar"* ]]; then echo "  $N: its mended depth could not be fetched, which does not say that it has none: nothing read, run it again"; exit 1; else echo "  $N: no mended depth kept, its own asked"; G="own-$N"; mkdir -p "$G"; find "$P" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "raw-$N"/keys-*.json "$G/"; fi; rm -rf got-mend
    ARGS+=(--walk "raw-$N" "$P" "$G")
  done
  bash scan/tools/tune-graph-in.sh "$GRAPH" . ${LIVE:+solve-said} || exit 1; SAID=(); [ -z "$LIVE" ] || [ ! -s solve-said/graph.json ] || SAID=(--graph solve-said)      # (live=: a graph of `lay start=live` or `graph` says of a walk not laid whether it stands by its ties, 6.87 (18); one of `live` does not, and such a walk is grey)
  [ -z "$WHY$MISS" ] || W+=(--kept "got-why/eave-carry-$WHY$MISS.json"); [ -z "$SHOW" ] || { rm -rf show; W+=(--show show --most "$SHOW"); }
  if [ -n "$REP" ]; then             # (each replay in a folder of its own, so that no graph of the six's can move it nor its own move them: the pictures and names of `names`, its raw depth as the phone sent it)
    for Q in ${REP//+/ }; do N="${Q%%:*}"; C="-"; [[ "$Q" == *:* ]] && C="${Q#*:}"; [[ ",$WALKS," != *",$N,"* ]] || { echo "$N is named as a walk and as a replay"; exit 1; }; mkdir -p replays; node scan/tools/tune-r2.mjs get got-raw "raw-$N.tar.*" > /dev/null; ls got-raw/raw-"$N".tar.* > /dev/null 2>&1 || { echo "$N: not packed yet (task pack)"; exit 1; }; cat got-raw/raw-"$N".tar.* | tar -xf - -C replays; rm -rf got-raw
      node scan/tools/tune-r2.mjs get got-small "small-$N.tar" || { echo "$N: its pictures are not made small and named yet (task names)"; exit 1; }; tar -xf "got-small/small-$N.tar" -C replays; rm -rf got-small
      # (names by another labeller than the six's would make every name of theirs another word)
      [ -z "$Y" ] || python -I -c 'import json, sys; k = [json.load(open(f)) for f in sys.argv[1:]]; k = [v["kinds"] if isinstance(v, dict) else v for v in k]; sys.exit(0 if k[0] == k[1] else 1)' "$Y" "replays/small-$N/yard-kinds.json" || { echo "$N: named by another labeller than the pack's: nothing read"; exit 1; }
      G="replays/own-$N"; mkdir -p "$G"; find "replays/raw-$N" -maxdepth 1 \( -name 'key-*.rdepth' -o -name 'key-*.sem' \) -exec cp -t "$G" {} +; cp "replays/raw-$N"/keys-*.json "$G/"; rm -f "replays/raw-$N/onref.json" "replays/raw-$N"/key-*.jpg; W+=(--replay "replays/raw-$N" "replays/small-$N" "$G" "$C"); done
    bash scan/tools/tune-graph-in.sh "$PUTBY" replays || exit 1; W+=(--kept "got-why/eave-carry-$WITH.json" --name "$RUN"); [ -z "$WRONG" ] || W+=(--wrong "$WRONG")
  fi
  echo "=============================================================="
  if [ -n "$LIVE" ]; then            # (as S4 runs it: the same line, the same four cores; the time told is the row's of (8))
    T0=$(date +%s); timeout 3600 python -I -u scan/tools/eave_carry.py live roof-edges.json "maps-$MADE" "${ARGS[@]}" "${SAID[@]}" --jobs 4 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] && [ -s roof-edges.json ] || { echo "live MADE NO FILE: not told"; exit 1; }
    echo "THE TIME (6.87 (8)): $(( $(date +%s) - T0 )) s for $(tr ',' '\n' <<< "$WALKS" | grep -c .) walks on this runner; 600 is what S4 gives it."; python -I scan/tools/eave_same.py "got-live/eave-carry-$LIVE.json" roof-edges.json; exit $?
  fi
  timeout 7200 python -I -u "scan/tools/$TOOL" run "$KIND-$RUN.json" "maps-$MADE" "${ARGS[@]}" "${W[@]}" 2>&1 | cut -c1-890; DONE=$?; [ -f "$KIND-$RUN.json" ] || { echo "NOTHING CAME OF IT: this lot is NOT TOLD"; exit 1; }
  if [ -n "$SHOW" ]; then            # (the tar alone is kept: no result is written over, and the page's drawings stay)
    [ "$DONE" = 0 ] && [ -s show/index.json ] || { rm -rf show; echo "NO PHOTO IS KEPT: it failed, or run $MISS did not come out again"; exit 1; }; tar -cf "eave-show-$RUN.tar" -C show . && node scan/tools/tune-r2.mjs put "eave-show-$RUN.tar"; C=$?; rm -rf show "eave-show-$RUN.tar"; exit "$C"
  fi
  if [ -n "$REP" ]; then             # (nothing is drawn, and the six's own kept file is not written)
    node scan/tools/tune-r2.mjs put "$KIND-$RUN.json" || exit 1; [ "$DONE" = 0 ] || { echo "NO WORD: it ended before it had told all, or the six walks did not come out again (its own lines say)"; exit 1; }; exit 0
  fi
  if [ -n "$COUNT" ]; then           # (counts alone: nothing is drawn, and missed='s own kept file is not written)
    node scan/tools/tune-r2.mjs put "$KIND-$RUN.json" || exit 1; [ "$DONE" = 0 ] || { echo "IT ENDED BEFORE IT HAD TOLD ALL"; exit 1; }; ! grep -qE '"word": "(NO WORD|VOID)"' "$KIND-$RUN.json" || { echo "NO WORD of the count from this run (its own lines say why)"; exit 1; }; exit 0
  fi
  node scan/tools/tune-r2.mjs put "$KIND-$RUN.json" || exit 1; [ -z "$WHY" ] || { [ "$DONE" = 0 ] || { echo "IT ENDED BEFORE IT HAD TOLD ALL"; exit 1; }; ! grep -q '"word": "VOID"' "$KIND-$RUN.json" || { echo "VOID: nothing was asked"; exit 1; }; exit 0; }
  if [ -n "$POOL" ]; then SEEN=0; else drawn "$KIND-$RUN.json" "$ST"; SEEN=$?; fi; [ "$DONE" = 0 ] || { echo "IT ENDED BEFORE ITS WORD: this lot is NOT TOLD; the edges found till then are kept"; exit 1; }
  [ "$SEEN" = 0 ] || { echo "THE RUN'S OWN RESULT IS KEPT AND ITS WORD ABOVE STANDS; only the drawing is wanting: undersides ${CARRY:+carry=yes }${MISS:+missed=yes }draw=$RUN"; exit 1; }
  ! grep -q '"word": "NO WORD"' "$KIND-$RUN.json" || { echo "NO WORD: run $MISS did not come out again. Were these its own words, and is the code of its search what it was?"; exit 1; }
  ! grep -q '"word": "VOID"' "$KIND-$RUN.json" || { echo "ALL OF IT IS VOID: nothing was asked, and it is no STOP"; exit 1; }; exit 0
fi
GRAPH=""
for w in "$@"; do case "$w" in graph=*) GRAPH="${w#*=}" ;; clean=*) CLEAN="${w#*=}" ;; tie=*) TIE="${w#*=}" ;; placed=*) PLACED="${w#*=}" ;; made=*) MADE="${w#*=}" ;; learn=*) LEARN="${w#*=}" ;; level=yes) LEVEL="--level" ;; sure=*) SURE="${w#*=}" ;; rule=*) RULE="${w#*=}" ;; evidence=*) EVID="${w#*=}" ;; only=*) ONLY="${w#*=}" ;; airrules=yes) AIRR="--air-rules" ;; photo=yes) PHOTO="--photo" ;; lockbox=yes) LOCKBOX="--lockbox" ;; bent=yes) BENT="--bent" ;; selftest=yes) SELF=yes ;; hang=yes) HANG=yes ;; surface=yes) SURF=yes ;; fill=yes) FILLED=yes ;; sheet=yes) SHEET=yes ;; why=level) LEVELWHY=yes ;; even=yes) EVEN=yes ;; leave=*) LEAVE="${w#*=}" ;; heights=old|heights=both) HEIGHTS="${w#*=}" ;; beside=yes) ASIDE=(--beside) ;; *) echo "not a word this knows: $w"; exit 1 ;; esac; done
[ -z "${SHEET:-}${LEAVE:-}${HEIGHTS:-}${LEVELWHY:-}${EVEN:-}" ] || [ "$WHAT" = dots ] || { echo "sheet=yes, why=level, even=yes, leave= and heights= are words of the task dots"; exit 1; }
if [ "$WHAT" = dots ]; then    # the 3D view's dots against the clean twin (tune_dots.py): made=<map>+<map>.. clean=<run> tie=<run> [hang=yes] [surface=yes] [fill=yes] [heights=old|both]
  # the judge, whichever: with heights=old its heights taken off as until 2027-01-02, with heights=both once each way and the two prints line beside line (docs/TWIN-TUNING.md 6.126). Its own end is this one's, the old way's only beside it
  judged() { local C; case "${HEIGHTS:-}" in
    both) python -I "$@" > now.txt 2>&1; C=$?; DOTS_HEIGHTS=old python -I "$@" > was.txt 2>&1 || echo "THE OLD WAY CAME TO NO GOOD END ($?): what stands beside is not whole"; python -I scan/tools/heights_beside.py now.txt was.txt || { cut -c1-890 now.txt; echo "THE TWO COULD NOT BE LAID BESIDE EACH OTHER: only the print as it is now is above"; C=1; }; return "$C" ;;
    old) echo "THE OLD WAY: heights taken off along the twin's upright, as until 2027-01-02, so every dot of the second lot stands 16.7 in aside (6.126). For old numbers only"; DOTS_HEIGHTS=old python -I "$@" 2>&1 | cut -c1-890; return "${PIPESTATUS[0]}" ;;
    *) echo "THE HEIGHTS are taken off along the map's own upright, as since 2027-01-02 (docs/TWIN-TUNING.md 6.126): no number here is to be set beside one printed before."; python -I "$@" 2>&1 | cut -c1-890; return "${PIPESTATUS[0]}" ;; esac; }
  [ "${HEIGHTS:-}" != both ] || python -I scan/tools/heights_beside.py --selftest || { echo "THE SELF-TEST FAILED: nothing read"; exit 1; }
  [ -z "${HEIGHTS:-}" ] || [ -n "$CLEAN" ] || { echo "heights= asks the twin's judge: clean= and tie= with it"; exit 1; }
  [ -z "${LEVELWHY:-}" ] || { [ -n "${SHEET:-}" ] && [ -z "${HEIGHTS:-}" ]; } || { echo "why=level goes beside sheet=yes, and without heights="; exit 1; }
  if [ -n "${EVEN:-}" ]; then      # even=yes: GROUND DOTS ASKED ALIKE FROM OVER AND UNDER (docs/TWIN-TUNING.md 6.129, frozen): the map made with the study word ground-even beside the same made without, the first of made= the one without. Nothing is kept: the print is all of it
    [ -z "${SHEET:-}${LEAVE:-}${LEVELWHY:-}${HEIGHTS:-}${HANG:-}${SURF:-}${FILLED:-}" ] && [[ "$MADE" =~ ^[a-z0-9]{1,20}[+][a-z0-9]{1,20}$ && ( -z "$CLEAN$TIE" || ( "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ ) ) ]] || { echo "dots even=yes made=<without the word>+<with it> [clean=<run> tie=<run>], and no other word of this task beside it"; exit 1; }
    python -I scan/tools/ground_even.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt; F=()
    [ -z "$CLEAN" ] || node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || { echo "the twin $CLEAN or its tie $TIE is not kept: NOTHING READ"; exit 1; }
    for M in ${MADE//+/ }; do { node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" "maps-$M/mapcloud.bin" 2> /dev/null; } || { echo "not kept, or without its 3D view: $M. NOTHING READ"; exit 1; }; rm -f "got/maps-$M.tar"; F+=("$M=maps-$M/mapcloud.bin"); done
    python -I scan/tools/ground_even.py beside "${F[@]}" ${CLEAN:+--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"} 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  if [ -n "${SHEET:-}${LEAVE:-}" ]; then      # sheet=yes: THE GROUND DRAWN AS ONE SURFACE (docs/TWIN-TUNING.md 6.122, frozen): step 0 by the dot files alone, and where clean= and tie= name a twin, step 1 by it. Nothing is kept: the print is all of it
    [ -n "${SHEET:-}" ] && [ -z "${HANG:-}${SURF:-}${FILLED:-}" ] && [[ "$MADE" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20})*$ && "${LEAVE:-0000000000000}" =~ ^[0-9]{13}([+][0-9]{13})*$ && ( -z "$CLEAN$TIE" || ( "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ ) ) ]] || { echo "dots sheet=yes made=<as live>+<the bundle>[+<told>..] [clean=<run> tie=<run>] [leave=<walk>[+<walk>..]], and no hang=, surface= or fill= beside it"; exit 1; }
    node scan/test/ground-sheet.test.js > self.txt 2>&1 || { tail -12 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt
    if [ -n "$CLEAN" ]; then python -I scan/tools/ground_sheet_judge.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt; fi; F=()
    [ -z "$CLEAN" ] || node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || { echo "the twin $CLEAN or its tie $TIE is not kept: NOTHING READ"; exit 1; }
    LV=(); if [ -n "${LEVELWHY:-}" ]; then LV=(--level); python -I scan/tools/ground_sheet_level.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt; fi
    for M in ${MADE//+/ }; do { node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" "maps-$M/mapcloud.bin" 2> /dev/null; } || { echo "not kept, or without its 3D view: $M. NOTHING READ"; exit 1; }; [ -z "${LEVELWHY:-}" ] || tar -xf "got/maps-$M.tar" "maps-$M/ground-passes.json" 2> /dev/null || echo "  $M: no near looks are kept beside it"; rm -f "got/maps-$M.tar"; F+=("$M=maps-$M/mapcloud.bin"); done
    ALONE=(); [ -n "$CLEAN" ] || ALONE=(--alone); node scan/tools/ground-sheet.mjs sheet "${ALONE[@]}" "${LV[@]}" ${LEAVE:+--leave "$LEAVE"} "${F[@]}" 2>&1 | cut -c1-890; [ "${PIPESTATUS[0]}" = 0 ] || exit 1
    C=0; [ -z "$CLEAN" ] || { judged scan/tools/ground_sheet_judge.py "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" sheet "${F[@]}"; C=$?; }      # (no twin: step 0 is all, and its last line says what follows)
    # why=level: WHY THE FLOOR STANDS HIGHER OR LOWER (docs/TWIN-TUNING.md 6.128, frozen): after the judge's own print, in no word of it
    [ -n "${LEVELWHY:-}" ] && [ "$C" = 0 ] || exit "$C"; echo "=============================================================="
    python -I scan/tools/ground_sheet_level.py sheet "${F[@]}" ${CLEAN:+--twin "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json"} ${LEAVE:+--leave "$LEAVE"} 2>&1 | cut -c1-890; exit "${PIPESTATUS[0]}"
  fi
  [[ "$MADE" =~ ^[a-z0-9]{1,20}([+][a-z0-9]{1,20})*$ && "$CLEAN" =~ ^[a-z0-9]{1,20}$ && "$TIE" =~ ^[a-z0-9]{1,20}$ ]] || { echo "made=<map>+<map>.. clean=<run> tie=<run>"; exit 1; }
  [[ -z "${FILLED:-}" || ( "$MADE" == *+* && -z "${HANG:-}${SURF:-}" ) ]] || { echo "fill=yes wants made=<A>+<B>, and neither hang=yes nor surface=yes beside it"; exit 1; }
  python -I scan/tools/tune_dots.py --selftest > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt; node scan/tools/tune-r2.mjs get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json" > /dev/null || exit 1; F=()
  for M in ${MADE//+/ }; do node scan/tools/tune-r2.mjs get got "maps-$M.tar" > /dev/null && tar -xf "got/maps-$M.tar" "maps-$M/mapcloud.bin" && F+=("$M=maps-$M/mapcloud.bin"); [ -z "${SURF:-}" ] || tar -xf "got/maps-$M.tar" "maps-$M/surface.npz"; [ -z "${FILLED:-}" ] || tar -xf "got/maps-$M.tar" "maps-$M/dot-from.npz" 2> /dev/null || echo "  $M: made without the study word dot-from"; [ -z "${FILLED:-}" ] || tar -xf "got/maps-$M.tar" "maps-$M/fill-said.json" 2> /dev/null || true; rm -f "got/maps-$M.tar"; done
  if [ -n "${HANG:-}" ]; then      # hang=yes: THE STRAYS AWAY FROM WALLS, a count and the words of docs/TWIN-TUNING.md 6.103 (every number fixed there), with both captures' air; the usual print is left to a run without it
    node scan/tools/tune-r2.mjs get got "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz" > /dev/null || { echo "not kept: the air of $CLEAN"; exit 1; }; [ "${#F[@]}" -gt 0 ] || { echo "none of these maps is kept: $MADE"; exit 1; }
    judged scan/tools/tune_dots.py --hang "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "got/$CLEAN-air-locked.npz" "got/$CLEAN-air-second.npz" "${F[@]}"; exit $?
  fi
  if [ -n "${SURF:-}" ]; then      # surface=yes: ONE SURFACE OF THE WALKS, the rules of docs/TWIN-TUNING.md 6.105
    node scan/tools/tune-r2.mjs get got "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz" > /dev/null || { echo "not kept: the air of $CLEAN"; exit 1; }; [ -f "maps-$MADE/surface.npz" ] || { echo "no surface.npz in the map $MADE (one map, made with the study word surface)"; exit 1; }
    judged scan/tools/tune_dots.py --surface "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "got/$CLEAN-air-locked.npz" "got/$CLEAN-air-second.npz" "maps-$MADE/mapcloud.bin" "maps-$MADE/surface.npz"; exit $?
  fi
  judged scan/tools/tune_dots.py "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "${F[@]}"; C=$?      # (a judge that died is this run's end too: until 6.126 it ended green)
  # fill=yes: after all that, of the second map beside the first (A+B), whose haze it was: by walk, and by the photos the bars asked and the rest (docs/TWIN-TUNING.md 6.119 (7), (14)). A third that is B without the newest walk's new depth (fill=<run>+part) tells whose the gain is; any other is passed over
  if [ -n "${FILLED:-}" ]; then
    [ "$(tr '+' '\n' <<< "$MADE" | wc -l)" = "${#F[@]}" ] || { echo "not every map of $MADE is kept: whose haze it was is not asked"; exit 1; }
    judged scan/tools/fill_learnt.py split "got/$CLEAN-clean.npz" "got/$TIE-twin-map.json" "${F[@]%/mapcloud.bin}" || C=$?; exit "$C"
  fi; exit "$C"
fi
if [ "$WHAT" = onphoto ]; then # the walks' picture from above laid on the aerial photo without a hand (on_photo.py): made=<map>
  for w in "$@"; do case "$w" in made=*|selftest=yes) ;; *) echo "onphoto takes made=<map> and selftest=yes, not $w"; exit 1 ;; esac; done; [[ "$MADE" =~ ^[a-z0-9]{1,20}$ ]] || { echo "made=<map>"; exit 1; }
  if [ -n "$SELF" ]; then python -I scan/tools/on_photo.py --selftest quick > self.txt 2>&1 || { tail -5 self.txt | cut -c1-890; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt; fi
  node scan/tools/tune-r2.mjs get got "maps-$MADE.tar" > /dev/null && tar -xf "got/maps-$MADE.tar" "maps-$MADE/mapcloud.bin" "maps-$MADE/surfaces-map.json" || { echo "not made yet, or without its 3D view: $MADE"; exit 1; }; rm -f "got/maps-$MADE.tar"
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || echo "MIND: npm ci failed, so the photo step may not start"; node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1; mkdir -p aerial
  node scan/tools/on-photo-get.mjs raw "maps-$MADE/surfaces-map.json" aerial 2> /dev/null | cut -c1-890; [ -f aerial/photos.json ] || { echo "NOT TOLD: the photo step kept nothing (it did not start, or the map could not be read)"; exit 1; }
  node scan/tools/on-photo-check.mjs lidar raw "maps-$MADE/surfaces-map.json" aerial 2> /dev/null | cut -c1-400      # (the lidar's picture, for the check below alone: the match never sees it)
  echo "=============================================================="
  timeout 10000 python -I -u scan/tools/on_photo.py run "onphoto-$RUN.json" "maps-$MADE/mapcloud.bin" aerial --jobs 4 --walk "$PACK" 2>&1 | cut -c1-890
  [ -f "onphoto-$RUN.json" ] && node scan/tools/on-photo-check.mjs say aerial "onphoto-$RUN.json" 2> /dev/null | cut -c1-700; rm -rf aerial; [ -f "onphoto-$RUN.json" ] || exit 1
  node scan/tools/tune-r2.mjs put "onphoto-$RUN.json"; exit 0
fi
if [ "$WHAT" = saves ]; then   # which save the walks are tied to, and what lies past its line (map-saves.mjs); made=<map name>
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
  node scan/tools/twin-r2.mjs parts "$PACK" m1 meta.json | tail -1; node scan/tools/lidar-built.mjs m1 m1-lidar.json | cut -c1-200
  node scan/tools/tune-r2.mjs get got "maps-${MADE:-none}.tar" > /dev/null && tar -xf "got/maps-$MADE.tar"
  node scan/tools/map-saves.mjs m1 "maps-$MADE/surfaces-map.json" m1-lidar.json; exit 0
fi
if [ "$WHAT" = packs ]; then   # each walk's parts, as the phone sent them, kept in the bucket as one file (twin-r2.mjs PACKS)
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"
  for W in ${WALKS//,/ }; do T=$(date +%s); node scan/tools/twin-r2.mjs parts "$W" "w-$W" 'cloud-*' 'labels-*' 'track-*' 'keys-*' 'key-*' 'feet-*' 'pts-*' 'near-*' 'weak-*' 'weaklabels-*' | tail -1; echo "  $(( $(date +%s) - T )) s to read"; [ -f "w-$W/refused.txt" ] || node scan/tools/twin-r2.mjs pack "$W" "w-$W"; rm -rf "w-$W" "${RUNNER_TEMP:-/tmp}/pack-$W.tar"; done; exit 0
fi
if [ "$WHAT" = pins ]; then    # how far off a thing pinned on each walk was put by the phone's own fix (live-fix.mjs; graph=<run>)
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; DS=()
  for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; DS+=("raw-$W"); done
  bash scan/tools/tune-graph-in.sh "${GRAPH:-none}" . || exit 1
  echo "=============================================================="; node scan/tools/live-fix.mjs "${DS[@]}"; exit 0
fi
if [ "$WHAT" = refs ]; then    # the map's reference from the walks where they lie (graph=<run>; none = where the map has them), each left out in turn; kept as a graph
  [ -n "${ASKED:-}" ] || WALKS="$FIVE"; DS=()
  for W in ${WALKS//,/ }; do node scan/tools/tune-r2.mjs get got-raw "raw-$W.tar.*" > /dev/null || exit 1; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; DS+=("raw-$W"); done
  [ -n "$GRAPH" ] && { bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; }
  npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
  echo "=============================================================="
  node --max-old-space-size=6000 scan/tools/reference-laid.mjs try graph "${DS[@]}" 2>&1 | cut -c1-890
  [ -n "$GRAPH" ] && node scan/tools/live-fix.mjs --also graph "${DS[@]}"
  tar -cf "graph-$RUN.tar" graph; node scan/tools/tune-r2.mjs put "graph-$RUN.tar"; exit 0
fi
[[ "$CLEAN" =~ ^[a-z0-9]{1,20}$ ]] || { echo "words: clean=<the clean twin's run>"; exit 1; }
TIE="${TIE:-$CLEAN}"
get() { node scan/tools/tune-r2.mjs get "$@" > /dev/null || { echo "could not be fetched: ${*:2}"; exit 1; }; }
say() { cut -c1-890; }
pack() { # <tar's own words...>: the study pack, unpacked here
  node scan/tools/study-r2.mjs get "$PACK" pack | tail -1; cat pack/study-pack-* | tar -xf - "$@"; rm -rf pack; }
raws() { for W in "$@"; do get got-raw "raw-$W.tar.*"; cat got-raw/raw-$W.tar.* | tar -xf -; rm -rf got-raw; done; if [ -n "$GRAPH" ]; then bash scan/tools/tune-graph-in.sh "$GRAPH" . || exit 1; fi; }
twin() { get got "$CLEAN-clean.npz" "$CLEAN-clean.json" "$TIE-twin-map.json"; mv "got/$CLEAN-clean.npz" got/clean.npz; mv "got/$CLEAN-clean.json" got/clean.json; mv "got/$TIE-twin-map.json" got/twin-map.json; }
made() { get got "maps-$MADE.tar"; tar -xf "got/maps-$MADE.tar"; rm "got/maps-$MADE.tar"; }
moved() { # the pack's walks moved again as the bench does, when the map was made so
  [ "$LEARN" = pack ] && return 0
  for D in $DIRS; do W="${D#m1-}"; get got "mend-$W.tar"; tar -xf "got/mend-$W.tar"; rm "got/mend-$W.tar"; echo -n "$W"; node scan/tools/tune-move.mjs "$D" "raw-$W" --mend "mend-$W" $([ "$LEARN" = drop ] && echo --drop); done; }
five() { DIRS=$(xargs < m1-dirs.txt); if [ -n "${ASKED:-}" ]; then K=""; for D in $DIRS; do case ",$ASKED," in *",${D#m1-},"*) K="$K $D" ;; esac; done; DIRS=${K# }; fi; IDS="${DIRS//m1-/}"; }
# selftest=yes: the tool proves itself on its made-up yards on this machine first, and reads nothing real if it does not
if [ -n "$SELF" ]; then python -I "scan/tools/tune_$WHAT.py" --selftest > self.txt 2>&1 || { tail -5 self.txt | say; echo "THE SELF-TEST FAILED: nothing read"; exit 1; }; tail -1 self.txt | say; fi
twin
case "$WHAT" in
  ground)
    pack; five; raws $IDS; made; moved
    PL=(); RW=(); MD=(); for W in $IDS; do get got "walk-$W-$PLACED.npz"; PL+=("got/walk-$W-$PLACED.npz"); RW+=("raw-$W"); [ -d "mend-$W" ] && MD+=("mend-$W"); done
    node scan/tools/lidar-built.mjs "m1-$PACK" m1-lidar.json | cut -c1-300
    MORE=("${ASIDE[@]}"); [ ${#MD[@]} -gt 0 ] && MORE+=(--mend "${MD[@]}"); [ -n "$SURE" ] && MORE+=(--sure "$SURE"); [ -n "$LEVEL" ] && MORE+=("$LEVEL")
    [ -n "$RULE" ] && { get got "tune-ground-$RULE.json"; MORE+=(--lockbox --rule "got/tune-ground-$RULE.json"); }
    echo "=============================================================="
    python -I scan/tools/tune_ground.py got/clean.npz got/twin-map.json m1-lidar.json "tune-ground-$RUN.json" --walks $DIRS --raw "${RW[@]}" --placed "${PL[@]}" --map "maps-$MADE/surfaces-map.json" --passes "maps-$MADE/ground-passes.json" "${MORE[@]}" 2>&1 | say
    [ -f "tune-ground-$RUN.json" ] && node scan/tools/tune-r2.mjs put "tune-ground-$RUN.json" ;;
  shapes)
    pack; five; raws $IDS; made; moved
    get ev "evidence-${EVID:-$RUN}.tar"; tar -xf "ev/evidence-${EVID:-$RUN}.tar"; rm -rf ev
    PL=(); LG=(); for W in $IDS; do get got "walk-$W-$PLACED.npz" "lag-$W.npz"; PL+=("got/walk-$W-$PLACED.npz"); LG+=("got/lag-$W.npz"); done
    [ -f m1-lidar.json ] || node scan/tools/lidar-built.mjs "m1-$PACK" m1-lidar.json | cut -c1-300
    MORE=(); [ -n "$ONLY" ] && MORE+=(--only "${ONLY//+/,}"); [ -n "$AIRR" ] && MORE+=("$AIRR"); [ "$LEARN" = pack ] || MORE+=(--mend .)
    echo "=============================================================="
    python -I scan/tools/tune_shapes.py . grid evidence got/clean.npz got/twin-map.json "tune-shapes-$RUN.json" --raw . --placed "${PL[@]}" --lag "${LG[@]}" --made "maps-$MADE" "${MORE[@]}" 2>&1 | say
    [ -f "tune-shapes-$RUN.json" ] && node scan/tools/tune-r2.mjs put "tune-shapes-$RUN.json" ;;
  lidar)
    get got "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz"
    npm ci --silent --no-audit --no-fund > /dev/null 2>&1 || true
    node scan/tools/twin-r2.mjs parts "$PACK" raw meta.json | tail -1
    node scan/tools/tune-lidar.mjs cells raw cells $PHOTO 2>&1 | say
    echo "=============================================================="
    python -I scan/tools/tune_lidar.py got/clean.npz got/twin-map.json "got/$CLEAN-air-locked.npz" "got/$CLEAN-air-second.npz" cells "tune-lidar-$RUN.json" $LOCKBOX "${ASIDE[@]}" 2>&1 | say
    [ -f "tune-lidar-$RUN.json" ] && node scan/tools/tune-r2.mjs put "tune-lidar-$RUN.json" ;;
  depth)
    mkdir -p work; cp got/clean.npz "work/$CLEAN-clean.npz"; cp got/clean.json "work/$CLEAN-clean.json"
    get work "$CLEAN-air-locked.npz" "$CLEAN-air-second.npz"
    (cd work && ln -s ../scan scan && ln -s ../public public && pack --wildcards '*/key-*.rdepth' '*/key-*.sdepth' '*/key-*.depth' '*/key-*.sem' '*/key-*.ade' '*/keys-*' '*/yard-kinds.json' && raws ${WALKS//,/ }); rm -f work/scan work/public
    for W in ${WALKS//,/ }; do get work "lag-$W.npz" "walk-$W-$PLACED.npz"; done
    echo "=============================================================="
    python -I scan/tools/tune_depth.py work "depth-$RUN.npz" --walks "$WALKS" --run "$PLACED" --clean "$CLEAN" $BENT $LOCKBOX 2>&1 | say
    [ -f "depth-$RUN.npz" ] && node scan/tools/tune-r2.mjs put "depth-$RUN.npz" ;;
  *) echo "ground | shapes | lidar | depth"; exit 1 ;;
esac
