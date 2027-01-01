#!/usr/bin/env python3
"""WHAT THE OWNER SAID OF THE NEW ROOF EDGES, AND THE WORD IT GIVES (core session, 2027-01-01; docs/TWIN-TUNING.md 6.120, whose rule was written before one was shown; no number of it is a word here).

    python -I scan/tools/owner_eaves.py word <folder of the second lot: eaves.json, eaves-said.json> <the first lot's>
    python -I scan/tools/owner_eaves.py --selftest

The owner answers on /ask.html?ask=eaves: here (an edge on the line or inside its dashes), off (an edge, but outside them), none, cant. "Can't tell" counts neither way. ONE BATCH FOR BOTH LOTS: no word until both have been asked (a lot with nothing to ask has a file that says so) and every place has an answer. The log: counts and feet.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SAYS = dict(here="yes, here", off="yes, but off the line", none="no roof edge here", cant="can't tell")
LEAST, SURE = 5, 4                           # places told for a word on W1; yeses for one on the dashes
LOTS = "second", "first"


def say(s):
    print(s, flush=True)


def w1(here, off, none):
    """6.120 (3) 1 -> the word on the edges"""
    n = here + off + none
    if n < LEAST:
        return "NOT TOLD"
    if here * 2 < n:
        return "CLOSED"
    return "LIVE" if none <= (0 if n < 7 else 1) else "ASKED EACH TIME" if none <= n // 4 else "CLOSED"


def dashes(here, off):
    """6.120 (3) 2 -> the word on the 8 in beside them. It is no word on W7's own sum, which adds a quarter of an inch to them at most"""
    return "NOT TOLD" if here + off < SURE else "SHOWN" if here * 2 >= here + off else "CLOSED"


def read(lots):
    """[(questions, answers)] -> the questions of the batch that stands, each with the owner's last word on it ('' none)"""
    from eyes_eaves import standing
    return [(a, next((x["say"] for x in standing(said) if x["ask"] == a["id"]), "")) for q, said in lots for a in (q or {}).get("asks", [])]


def word(lots, say=say):
    A = read(lots); n = {k: sum(v == k for _, v in A) for k in SAYS}; ft = {k: sum(a["ft"] for a, v in A if v == k) for k in SAYS}; left = sum(v not in SAYS for _, v in A); out = [l for l, (q, _) in zip(LOTS, lots) if q is None]  # noqa: E741
    say(f"THE OWNER ON THE NEW ROOF EDGES (docs/TWIN-TUNING.md 6.120): {len(A)} places asked; " + "; ".join(f"{s} {n[k]} ({ft[k]} ft)" for k, s in SAYS.items()) + f"; not answered yet {left}.")
    runs = sorted({a["of"] for a, _ in A}); say("  By the run that found them: " + "; ".join(f"{r}: " + ", ".join(f"{SAYS[k]} {m}" for k in SAYS if (m := sum(a["of"] == r and v == k for a, v in A))) for r in runs) + ". How far off it was drawn as: here " + (", ".join(str(a["doubt"]) for a, v in A if v == "here") or "-") + "; off " + (", ".join(str(a["doubt"]) for a, v in A if v == "off") or "-") + " in.")
    if out or not A or left:
        say("NO WORD YET: " + (f"the {' and the '.join(out)} lot has not been asked, and the batch is one for both (S12, ask=eaves)." if out else "nothing was found to ask on either lot: W1 is NOT TOLD." if not A else "a word is given when every place has an answer; can't tell is one.")); return None
    a, b = w1(n["here"], n["off"], n["none"]), dashes(n["here"], n["off"]); t = n["here"] + n["off"] + n["none"]
    say(f"W1, THE EDGES BY POOLED DEPTH: {a}. Of {t} places told {n['none']} have no roof edge, {n['here']} have it where it was drawn. THE DASHES, 8 IN AND A LITTLE: {b}. Of {n['here'] + n['off']} real edges {n['here']} lie inside them. W7's own sum is not tried by this, and its row stays."); say("WHAT IT CANNOT SAY: " + weak(t, n["none"], sum(bool(q["asks"]) for q, _ in lots))); return a, b


def chance(n, m, p):
    """How often m or fewer of n are wrong when p of all are"""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(m + 1))


def weak(n, m, lots=2):
    return f"{n} places of {'two lots' if lots == 2 else 'one lot, for the other had none to ask'}, chosen for being the longest. If 3 in 10 of all such edges were made up, {m} or fewer wrong of {n} would still come {100 * chance(n, m, .3):.0f} times in 100." if n else "nothing was told."


def selftest(say=say):
    L = {(h, o, x): w1(h, o, x) for h in range(9) for o in range(9 - h) for x in range(9 - h - o)}
    for k, v in {(8, 0, 0): "LIVE", (4, 3, 1): "LIVE", (4, 2, 1): "LIVE", (3, 2, 0): "LIVE", (4, 0, 1): "ASKED EACH TIME", (5, 0, 1): "ASKED EACH TIME", (4, 2, 2): "ASKED EACH TIME", (5, 0, 2): "CLOSED", (5, 0, 3): "CLOSED", (3, 5, 0): "CLOSED", (2, 3, 0): "CLOSED", (4, 0, 0): "NOT TOLD", (0, 0, 0): "NOT TOLD"}.items():
        assert L[k] == v, (k, L[k], v)
    rank = {"CLOSED": 0, "ASKED EACH TIME": 1, "LIVE": 2, "NOT TOLD": None}      # (one more wrong place never makes a word better)
    assert all(rank[L[h, o, x + 1]] <= rank[v] for (h, o, x), v in L.items() if (h, o, x + 1) in L and rank[v] is not None); assert [dashes(*q) for q in ((3, 0), (2, 2), (1, 3), (5, 3))] == ["NOT TOLD", "SHOWN", "CLOSED", "SHOWN"]
    q = dict(asks=[dict(id=f"q-{i}", ft=5 - i // 2, doubt=8, of="p1") for i in range(6)]); x = lambda i, s, **m: dict(dict(id=f"s{i}{s}", ask=f"q-{i}", say=s, line={}, **m), line=dict(a=[0]))  # noqa: E731
    no = dict(asks=[]), None                    # (a lot asked of which no photo showed a place)
    A = dict(answers=[x(i, s) for i, s in enumerate(("here", "here", "here", "off", "off", "none"))]); log = []; assert word([(q, A), no], log.append) == ("ASKED EACH TIME", "SHOWN") and "1 (3 ft)" in log[0], log
    A["answers"] += [x(5, "cant")]; assert word([(q, A), no], log.append) == ("LIVE", "SHOWN"), "can't tell counts neither way, and the last word stands"; A["answers"] += [dict(id="u", undo="s5cant")]; assert word([(q, A), no], log.append)[0] == "ASKED EACH TIME"
    A["answers"] += [dict(id="u2", undo="s0here")]; assert word([(q, A), no], log.append) is None and "NO WORD YET" in log[-1]; assert word([no, (q, None)], log.append) is None and word([no, no], log.append) is None
    assert word([(q, dict(answers=[x(i, "cant") for i in range(6)])), no], log.append) == ("NOT TOLD", "NOT TOLD"); assert abs(chance(8, 1, .3) - .2553) < 1e-3
    full = dict(answers=[x(i, "here") for i in range(6)]); assert word([(q, full), no], log.append) == ("LIVE", "SHOWN") and "one lot" in log[-1]; assert word([(q, full), (None, None)], log.append) is None and "the first lot has not been asked" in log[-1]; assert word([(None, None), (q, full)], log.append) is None and "the second lot" in log[-1]
    say("owner_eaves: ok; every word on both sides of its number, one more wrong place never makes a word better, no word while a place or a lot waits")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] != ["word"] or len(a) != 3:
        raise SystemExit(__doc__)
    J = lambda d, f: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else None  # noqa: E731
    word([(J(d, "eaves.json"), J(d, "eaves-said.json")) for d in a[1:]])


if __name__ == "__main__":
    main(sys.argv[1:])
