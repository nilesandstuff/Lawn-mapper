"""
A NUMBER ON TRIAL (core session, 2026-12-23; docs/TWIN-TUNING.md 5b): the environment variable TUNE_NEW holds words, some with a number, as
"thinwall=0.7 lens=1.02"; a word not there is the rule as it stands. Only the bench (S12 make) sets it; the map's update never does.
"""
import os


def number(word, default):
    for w in os.environ.get("TUNE_NEW", "").replace(",", " ").split():
        if w.startswith(word + "="):
            return float(w.split("=", 1)[1])
    return default


# THE LENS AS LONG AS THE TWIN HAS IT (6.11, 6.14): a picture's rays, as the phone's own length gives them, are 0.4 to 0.7 degree too wide at its top and foot;
# a straight lens 2% longer fits best on five walks of six. 1: the phone's own. And THE SMOOTHED DEPTH'S FILL no farther than this (m): past 10 ft what
# it fills is grossly wrong 37-75% of the time (6.14).
LENS, FILL_M = number("lens", 1.0), number("fill", float("inf"))
# HOW FAR THE PHOTOS' OWN DEPTH IS TAKEN FOR TREES (m; cast_plants.py: 4 since 2026-12-01, when the walks lay feet apart and nothing could take the wrong ones out again)
CAST_REACH = number("castreach", 4.0)
# HOW HIGH A BUILDING'S NEVER-SEEN INSIDE STANDS (surfaces.py fill_top; 6.28): the middle of this many solid squares nearest it. 0, which is what TUNE_OLD=filltop
# turns it back to: the tallest solid square within 8 ft.
# PLANT BY THE YARD LABELLER'S WORD TOO (cast_plants.py; docs/TWIN-TUNING.md 6.37): 0 the phone's "tree" alone, as it is; 1 also what the yard labeller calls tree, evergreen or
# shrub; 2 also its low plants. Only where a walk's pictures have its answers beside them (key-*.yk, yard-kinds.json)
CAST_YARD = int(number("castyard", 0))
# HOW FAR INSIDE THE LINE ITS WALLS MAKE A LIDAR SHAPE IS DRAWN (ft; surfaces.py; docs/TWIN-TUNING.md 6.33: the finished drawing ends a foot too far out). 0: on the line, as it is
WALL_IN = number("wallin", 0.0)
FILL_TOP = 0 if "filltop" in os.environ.get("TUNE_OLD", "").replace(",", " ").split() else int(number("filltop", 9))
