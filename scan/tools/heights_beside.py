#!/usr/bin/env python3
"""
ONE PRINT, TAKEN BOTH WAYS, LINE BESIDE LINE (core session, 2027-01-02; docs/TWIN-TUNING.md 6.126; S12 task dots, heights=both). The judge of the 3D view's dots ran twice over the same kept maps: with the heights taken off where they belong, and as until 2027-01-02, when every dot of the second lot stood 16.7 in aside.

    python -I scan/tools/heights_beside.py <the print as it is now> <the print the old way>
    python -I scan/tools/heights_beside.py --selftest

Each line as it is now; under it the old one, marked WAS, where it says anything else. Last, the lines whose WORDS are others. It reads two texts and knows no rule.
"""
import difflib
import re
import sys

WORDS = re.compile(r"NOT TOLD|NOT REACHED|DOES NOT GO|NOT PASSED|PROVES NOTHING|NOT MADE|NOT SHOWN|does not pass|THE WALL'S LAYER IS FULL|NO SIGN OF EITHER|ONE PLACE|\b(?:HOLDS?|FAILS?|VOID|CLOSED|REACHED|GOES|PASSES|STRUCK|BETWEEN|WAITS|MANY|FEW|TOO FEW|HELPS|STOP|THE SAME|NO|YES)\b")
TIMES = re.compile(r"\b\d+(?:\.\d+)? s\b\.?")      # (how long a step took is no number of a map)
CUT = 890


def paired(a, b):
    """The lines of both, each with its like -> [(now or None, was or None)]"""
    if len(a) == len(b):
        return list(zip(a, b))
    out, key = [], lambda v: [re.sub(r"[-+]?\d[\d,.]*", "#", x)[:24] for x in v]
    for op, i, j, k, m in difflib.SequenceMatcher(None, key(a), key(b), autojunk=False).get_opcodes():
        x, y = a[i:j], b[k:m]; out += list(zip(x, y)) if len(x) == len(y) else [(v, None) for v in x] + [(None, v) for v in y]
    return out


def beside(now, was, say=print):
    rows = paired(now, was); others = []; plain = lambda v: TIMES.sub("", v or "")  # noqa: E731
    for x, y in rows:
        if x is not None:
            say(x[:CUT])
        if x is None or y is None or plain(x) != plain(y):
            say("    WAS: " + (y.strip()[:CUT] if y is not None else "no such line"))
        p, q = WORDS.findall(x or ""), WORDS.findall(y or "")
        if p != q:
            others.append((x if x is not None else y, p, q))
    say(f"HEIGHTS, NOW AND AS THEY WERE (docs/TWIN-TUNING.md 6.126): {sum(x is None or y is None or plain(x) != plain(y) for x, y in rows)} of {len(rows)} lines are others. THE LINES WHOSE WORDS ARE OTHERS (as it was -> as it is): {len(others) or 'none'}.")
    for x, p, q in others:
        k = [f"{b} -> {a}" for a, b in zip(p, q) if a != b] if len(p) == len(q) else [f"{', '.join(q) or 'no word'} -> {', '.join(p) or 'no word'}"]; say(f"  {x.strip()[:110]} ..: " + "; ".join(k) + ".")
    return others


def selftest():
    a = ["T: run 3 s.", "  m: the walls, off the twin's 20.9 (1,234): R HOLDS.", "  m: D4 LEVEL 0.26: HOLDS.", "same"]; b = ["T: run 9 s.", "  m: the walls, off the twin's 21.8 (1,201): R FAILS.", "  m: D4 LEVEL 0.25: HOLDS.", "same"]; L = []
    o = beside(a, b, L.append); assert len(o) == 1 and L[0] == a[0] and L[2] == "    WAS: " + b[1].strip() and "2 of 4 lines are others" in L[-2] and L[-1].endswith("FAILS -> HOLDS.") and "same" in L, L
    L = []; o = beside(a, b[:2] + b[3:], L.append); assert len(o) == 2 and L.count("    WAS: no such line") == 1 and L.count("same") == 1, L      # (a line more on one side: the rest keep their likes)
    L = []; assert not beside(a, a, L.append) and not any("WAS:" in v for v in L) and "none" in L[-1], L
    L = []; beside(["x" * 2000], ["y" * 2000], L.append); assert max(map(len, L)) <= CUT + 9, "a line too long for the log"
    print("heights_beside selftest: ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else beside(*(open(f, encoding="utf-8", errors="replace").read().splitlines() for f in sys.argv[1:3]))
