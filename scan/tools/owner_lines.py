#!/usr/bin/env python3
"""WHAT THE OWNER SAID OF THE ROOF EDGE LINES THE MAP SHOWS, AND THE WORDS IT GIVES (core session, 2027-01-01; docs/TWIN-TUNING.md 6.121, whose rule was written before one was shown; no number of it is a word here).

    python -I scan/tools/owner_lines.py word <folder of the second lot: lines.json, lines-said.json> <the first lot's>
    python -I scan/tools/owner_lines.py --selftest

A kind's word is of both lots together, and none is given until both have been asked and every place has an answer. "Can't tell" counts neither way. A "here" on a line put wrong on purpose takes the weight from every yes, and never from a no; an "off" there makes every "off" a possible no. Which those were is told only with the words, and no place is named. What stops being drawn: roof-no.mjs.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from owner_eaves import LOTS, SAYS, chance, read, say  # noqa: E402

KINDS = dict(carried="CARRIED ON BY THE PHOTOS", depth="MEASURED BY THE PHONE")


WIDE = 12                                    # in each way: dashes opener than this at either end are no test of the inches
NOT_THERE = "NOT SHOWN TO LIE WHERE DRAWN"
WORSE = "FAIL", NOT_THERE, "MIXED", "NOTHING AGAINST THEM"


def kind(cls, here, off, none, fooled="none"):
    """6.121 (4) 3, 4 and 6 -> the word on a kind of line. fooled: the yes that a line put wrong on purpose was given: here, off, or none"""
    n = here + off + none
    if n < (3 if cls == "carried" else 2):
        return "NOT TOLD"
    if none >= 2 and none * 2 >= n:
        return "FAIL"
    if fooled == "here":
        return "NOT TOLD"
    w = NOT_THERE if here * 2 < n else "MIXED" if none else "NOTHING AGAINST THEM"
    if fooled == "off" and off:                  # (an "off" may have meant no edge: the worse of the two readings, but FAIL is for a plain "no")
        w = min(w, max(kind(cls, here, 0, none + off), NOT_THERE, key=WORSE.index), key=WORSE.index)
    return w


def tries(a):
    """Whether this carried place tries W7: on its own walk's photos, and its dashes not too wide to say anything"""
    return a["cls"] == "carried" and a.get("own", True) and max(a["doubts"]) <= WIDE


def inches(here, off, fooled="none"):
    """6.121 (4) 5 and 6 -> the word on W7, by the places that try it"""
    if here + off < 3 or fooled == "here":
        return "NOT TOLD"
    w = "MAY BE SHOWN" if here * 2 >= here + off else "TOO SMALL" if not here and off >= 4 else "BETWEEN"
    return w if fooled == "none" or w == "MAY BE SHOWN" else "NOT TOLD"


STAYS = "What was called \"no roof edge\" goes (EDGES_NO: said), the rest stay drawn. No step may use them until it is known why they lie off."
DOES = {("carried", "FAIL"): "The carried and bridged feet go off both maps, but where the owner said \"here\" (EDGES_NO: measured), once the owner has been told how many, and how many of them are on lines nobody was asked about: for those it is a guess; no step is built on a carried foot.", ("carried", "MIXED"): "What was called \"no roof edge\" goes (EDGES_NO: said), the rest stay drawn; eight more carried places before any step is built on them.", ("carried", "NOTHING AGAINST THEM"): "Drawn as today. It is no leave to cut a roof by them.",
        ("depth", "FAIL"): "No step may use the measured lines, and the owner is asked whether they shall stay drawn.", ("depth", "MIXED"): "What was called \"no roof edge\" goes (EDGES_NO: said); eight measured places before they serve in any step.", ("depth", "NOTHING AGAINST THEM"): "Drawn as today.", ("carried", NOT_THERE): STAYS, ("depth", NOT_THERE): STAYS}


def word(lots, say=say):
    A = read(lots); left = sum(v not in SAYS for _, v in A); out = [l for l, (q, _) in zip(LOTS, lots) if q is None]  # noqa: E741
    say(f"THE OWNER ON THE ROOF EDGES THE MAP SHOWS (docs/TWIN-TUNING.md 6.121): {len(A)} places asked, {len(A) - left} answered.")
    if out or not A or left:
        say("NO WORD YET: " + (f"the {' and the '.join(out)} lot has not been asked, and the batch is one for both (S12, ask=lines)." if out else "nothing was found to ask on either lot." if not A else "the words are given when every place has an answer; can't tell is one.")); return None
    N = {c: {k: sum(a["cls"] == c and v == k for a, v in A) for k in SAYS} for c in (*KINDS, "planted")}; p = N["planted"]; fooled = "here" if p["here"] else "off" if p["off"] else "none"
    t = sum(p.values()); say(f"  Put wrong on purpose: {t}" + (": " + ", ".join(f"{SAYS[k]} {n}" for k, n in p.items() if n) + "." if t else ".") + {"here": " A YES WAS GIVEN WHERE NO EDGE WAS MEANT: the yeses of this batch count for nothing, keep nothing drawn, and the noes stand. That place is to be shown to the owner openly: there may be a board there.", "off": " So \"off\" may mean an edge 3 ft away, or none, on the others too: each is read the worse way, and W7 by its \"here\" alone.", "none": " None was taken for an edge." if t else " So nobody can tell whether the yeses are habit."}[fooled])
    W = {}
    for c, name in KINDS.items():
        n = N[c]; W[c] = kind(c, n["here"], n["off"], n["none"], fooled); T = n["here"] + n["off"] + n["none"]
        say(f"THE LINES {name}: {W[c]}. " + ", ".join(f"{s} {n[k]} ({sum(a['ft'] for a, v in A if a['cls'] == c and v == k)} ft)" for k, s in SAYS.items()) + f". {DOES.get((c, W[c]), '')}" + (f" If 3 in 10 of all such feet were made up and each were called \"no roof edge\", {n['none']} or fewer of {T} would still come {100 * chance(T, n['none'], .3):.0f} times in 100; oftener where one is called \"off\"." if W[c] in ("MIXED", "NOTHING AGAINST THEM") else ""))
    Q = [(a, v) for a, v in A if tries(a)]; n = {k: sum(v == k for _, v in Q) for k in ("here", "off")}; W["w7"] = inches(n["here"], n["off"], fooled); d = lambda q: ", ".join("-".join(map(str, sorted(a["doubts"]))) for a in q) or "none"; of = lambda c, k: [a for a, v in A if a["cls"] == c and v == k]; out = lambda k: d([a for a in of("carried", k) if not tries(a)])  # noqa: E731
    say(f"W7, HOW UNSURE A CARRIED EDGE IS, IN INCHES: {W['w7']}. Of {n['here'] + n['off']} carried places with an edge that try it {n['here']} have it inside the line's own inches. Were those right, about half to 6 in 10 would (49 to 62 in 100: 6.121 (2)). Inside (in): {d([a for a, v in Q if v == 'here'])}; outside: {d([a for a, v in Q if v == 'off'])}.")
    say(f"  Not counted for W7, dashes over {WIDE} in or on another walk's photos alone: inside {out('here')}; outside {out('off')}. The measured ones, no word: inside {d(of('depth', 'here'))}; outside {d(of('depth', 'off'))}.")
    far = sum(not a.get("own", True) for a, _ in A); say("WHAT THIS CANNOT SAY: nothing of the lines left out (of the walk kept unread, grey, bridged, seen well by no photo); nor whether a walk stands right, for " + (f"{len(A) - far} of the {len(A)} places were asked on the line's own walk's photos (the other {far} on another walk's: there an \"off\" may be the two walks' places)." if far else "each line was asked on its own walk's photos.")); return W


def selftest(say=say):
    X, M, G, F = NOT_THERE, "MIXED", "NOTHING AGAINST THEM", "FAIL"
    for (c, *n), v in {("carried", 4, 0, 0): G, ("carried", 2, 1, 1): M, ("carried", 2, 2, 0): G, ("carried", 1, 1, 1): X, ("carried", 0, 4, 0): X, ("carried", 1, 3, 0): X, ("carried", 1, 1, 2): F, ("carried", 2, 0, 0): "NOT TOLD", ("carried", 0, 0, 3): F, ("carried", 4, 0, 2): M, ("carried", 3, 0, 2): M, ("carried", 2, 1, 2): X, ("carried", 3, 0, 3): F,
                       ("depth", 1, 1, 0): G, ("depth", 0, 2, 0): X, ("depth", 1, 0, 1): M, ("depth", 0, 1, 1): X, ("depth", 0, 0, 2): F, ("depth", 0, 0, 1): "NOT TOLD", ("depth", 2, 0, 1): M, ("depth", 1, 0, 2): F, ("depth", 3, 0, 2): M}.items():
        assert kind(c, *n) == v, (c, n, v)
    for (c, *n), v in {("carried", 4, 0, 0): G, ("carried", 3, 1, 0): M, ("carried", 2, 2, 0): X, ("carried", 0, 4, 0): X, ("carried", 2, 0, 2): F, ("depth", 1, 1, 0): M, ("depth", 2, 0, 0): G, ("depth", 0, 2, 0): X}.items():
        assert kind(c, *n, "off") == v, ("off", c, n, v)
    R = {v: i for i, v in enumerate(WORSE)}
    for c in KINDS:                                # (one more "no", or "off", in place of nothing or of a "here" never makes a word better; and a yes given to a line put wrong on purpose leaves only FAIL standing)
        for h in range(7):
            for o in range(7):
                for x in range(7):
                    for f in ("none", "off"):
                        a = kind(c, h, o, x, f); assert a == "NOT TOLD" or R[kind(c, h, o, x + 1, f)] <= R[a] and (not h or R[kind(c, h - 1, o + 1, x, f)] <= R[a]), (c, h, o, x, f)
                    a, f, g = kind(c, h, o, x), kind(c, h, o, x, "here"), kind(c, h, o, x, "off"); assert f == (a if a == F else "NOT TOLD") and (a == g == "NOT TOLD" or R[g] <= R[a]) and (g == F) == (a == F)
    assert [inches(*q) for q in ((2, 0), (2, 1), (2, 2), (1, 2), (0, 3), (0, 4), (0, 4, "off"), (1, 3, "off"), (3, 1, "off"), (4, 0, "here"))] == ["NOT TOLD", "MAY BE SHOWN", "MAY BE SHOWN", "BETWEEN", "BETWEEN", "TOO SMALL", "NOT TOLD", "NOT TOLD", "MAY BE SHOWN", "NOT TOLD"]
    c = dict(cls="carried", doubts=[7, 12], own=True); assert tries(c) and not tries(dict(c, own=False)) and not tries(dict(c, doubts=[13, 7])) and not tries(dict(c, cls="depth"))
    q = lambda p: dict(asks=[dict(id=f"{p}{i}", cls=c, ft=5, doubts=[7, 4]) for i, c in enumerate(("depth", "carried", "planted", "carried"))])  # noqa: E731
    x = lambda p, *s: dict(answers=[dict(id=f"s{p}{i}", ask=f"{p}{i}", say=v, line=dict(a=[0])) for i, v in enumerate(s) if v]); log = []  # noqa: E731
    go = lambda s, f: word([(q("a"), x("a", *s)), (q("b"), x("b", *f))], log.append)  # noqa: E731
    assert go(("here", "here", "none", "off"), ("off", "none", "cant", "here")) == dict(carried="MIXED", depth="NOTHING AGAINST THEM", w7="MAY BE SHOWN"); s = "\n".join(log); assert "Inside (in): 4-7, 4-7; outside: 4-7" in s and "None was taken for an edge" in s, s
    assert go(("here", "here", "here", "here"), ("here", "here", "none", "here")) == dict(carried="NOT TOLD", depth="NOT TOLD", w7="NOT TOLD") and go(("none", "none", "here", "none"), ("here", "here", "none", "here"))["carried"] == "FAIL"; n = len(log); assert go(("here", "", "none", "off"), ("off", "none", "cant", "here")) is None and not any("purpose" in v for v in log[n:]), "nothing of those put wrong is told while a place waits"
    # every line off, the two put wrong on purpose too: no clean word comes of it
    log.clear(); assert go(("off",) * 4, ("off",) * 4) == dict(carried=NOT_THERE, depth=NOT_THERE, w7="NOT TOLD"); s = "\n".join(log); assert "Drawn as today" not in s and "3 in 10" not in s and "each line was asked on its own" in s, s
    # places that do not try W7 are told and not counted
    z = q("a"); z["asks"][1].update(doubts=[19, 12]); z["asks"][3].update(own=False); log.clear(); assert word([(z, x("a", "here", "here", "none", "off")), (q("b"), x("b", "here", "here", "none", "here"))], log.append) == dict(carried="NOTHING AGAINST THEM", depth="NOTHING AGAINST THEM", w7="NOT TOLD"); s = "\n".join(log); assert "inside 12-19; outside 4-7. The measured" in s and "7 of the 8 places" in s, s
    assert word([(q("a"), x("a", *["here"] * 4)), (None, None)], log.append) is None and "the first lot has not been asked" in log[-1] and word([(dict(asks=[]), None)] * 2, log.append) is None; one = word([(q("a"), x("a", "here", "here", "none", "off")), (dict(asks=[]), None)], log.append); assert one == dict(carried="NOT TOLD", depth="NOT TOLD", w7="NOT TOLD"); assert all(len(v) < 890 for v in log)
    say("owner_lines: ok; one more wrong place never makes a word better, a yes to a line put wrong on purpose leaves only FAIL standing, no word while a place or a lot waits")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] != ["word"] or len(a) != 3:
        raise SystemExit(__doc__)
    J = lambda d, f: json.load(open(os.path.join(d, f))) if os.path.exists(os.path.join(d, f)) else None  # noqa: E731
    word([(J(d, "lines.json"), J(d, "lines-said.json")) for d in a[1:]])


if __name__ == "__main__":
    main(sys.argv[1:])
