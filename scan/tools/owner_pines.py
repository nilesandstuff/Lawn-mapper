#!/usr/bin/env python3
"""WHAT THE OWNER SAID OF THE TWELVE CROWNS, AND WHAT IT LEADS TO (core session, 2027-01-02; docs/TWIN-TUNING.md 6.125, whose rule was written before one was shown; no number of it is a word here).

    python -I scan/tools/owner_pines.py word <folder: pines.json, pines-said.json> <pines-<run>.json> <pines-told-<run>.json, to be made> [--now]
    python -I scan/tools/owner_pines.py --selftest

The owner answers on /ask.html?ask=pines. No word and no file until every crown shown has an answer; --now: on those that have one. The file is what pine_trail.py told reads: {crown: one of its WORDS_OF}.
Of the crowns the owner calls evergreen, how many each of today's labeller, the one before it and the green test names so; of those told NOT to be evergreens (a bare tree, ivy or moss on one, a bush), how many each names wrongly. The log: counts.
THE WORD COUNTS SEPARATE PLACES, NOT CROWNS: pine_trail.py cut can make several crowns of one broad tree, and four answers about one tree are one answer.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pine_trail as PT  # noqa: E402

TO = dict(evergreen="evergreen", both="both", bush="bush", ivy="ivy", bare="bare", cant="cannot tell", outline="wrong thing")       # the page's word -> pine_trail.py's ("either" is not on the page: it counted for no side there, as "cannot tell" does)
NOT = ("bare", "ivy", "bush")
SORTS = NAMED, WAS, GREEN, NONE = "named evergreen", "so named only by the labeller before", "green, not so named by either", "none of these"     # (pine_trail.py pick)
LEAST, RIGHT, WRONG, LUCK, LESSON = 6, 3, 1, .05, 4
ONE_PLACE = 30                               # ft: crowns whose middles are nearer than this may be one tree (the cut of a made-up bare tree 50 ft across leaves three crowns this far apart 3 times in 100, one of 40 ft never)
NEXT = {
    "THE OLDER IS RIGHT": "a trial map, its switch off: where today's labeller names a plant and the one before it says evergreen, the cell is evergreen; no other rule moves. Before the owner's eyes beside today's map; not live by this",
    "GREEN IS RIGHT": "a trial map, its switch off: a cell named a plant, over 6 ft up and green in its photo, is evergreen; no other rule moves, and only walks of the bare months. Before the owner's eyes beside today's map; not live by this",
    "BOTH ARE RIGHT": "the two trial maps, one for the labeller before and one for green, each beside today's before the owner's eyes; not live by this",
    "A LESSON": "today's labeller misses them, and neither the older one nor green was shown to tell them: a lesson from the owner's names of these crowns and curated public pictures of yard evergreens. On Modal: ASK THE OWNER FIRST, with the runs and the cost",
    "THE PINES STAND ELSEWHERE": "the map is right about most of what it was asked; nothing is built. Ask the owner to point at one pine, on a photo or on the map, and follow that one",
    "MIXED": "nothing is built on these",
    "NOT TOLD": "nothing is built: too few separate trees could be told on the photos",
}
say = PT.say


def places(X, ft=ONE_PLACE):
    """Middles of crowns (east, north, m) -> how many separate places they are: the most of them that stand ft or more from each other"""
    near = [sum(1 << j for j, b in enumerate(X) if math.dist(a, b) < ft * PT.FT) for a in X]; most = lambda left: 0 if not left else max(1 + most(left & ~near[(left & -left).bit_length() - 1]), most(left & (left - 1)))  # noqa: E731
    return most((1 << len(X)) - 1)


def luck(a, n, b, m):
    """If a name told nothing: how often a or more of its n crowns would be evergreen by chance, when a + b of all n + m are"""
    k = a + b; return sum(math.comb(n, i) * math.comb(m, k - i) for i in range(a, min(n, k) + 1)) / math.comb(n + m, k)


def holds(mine, none, rest):
    """Each (evergreen, not), in separate places: the crowns this sign alone speaks for, those nothing speaks for, and those and the other sign's together -> whether it is right, and by how little luck"""
    p = min(luck(mine[0], sum(mine), o[0], sum(o)) for o in (none, rest)); return mine[0] >= RIGHT and mine[1] <= WRONG and p <= LUCK + 1e-9, p


def rule(n):
    """n: of these sorts together, in how many separate places stand (evergreens, not evergreens) -> the word"""
    E, N = n(*SORTS)
    if E + N < LEAST:
        return "NOT TOLD"
    older, green = holds(n(WAS), n(NONE), n(NONE, GREEN))[0], holds(n(GREEN), n(NONE), n(NONE, WAS))[0]
    # (the two signs together: three right of each, one wrong in all at most, and too seldom by luck beside the crowns nothing speaks for)
    if min(n(WAS)[0], n(GREEN)[0]) >= RIGHT and holds(n(WAS, GREEN), n(NONE), n(NONE))[0]:
        return "BOTH ARE RIGHT"
    if older or green:
        return "BOTH ARE RIGHT" if older and green else "THE OLDER IS RIGHT" if older else "GREEN IS RIGHT"
    return "A LESSON" if n(WAS, GREEN, NONE)[0] >= LESSON else "THE PINES STAND ELSEWHERE" if 4 * E <= E + N else "MIXED"


def names(c, sort):
    """Which of the three call this crown evergreen: by its sort, and where its sort was settled before a sign was asked, by the share pick asks of its cells"""
    return sort == NAMED, sort == WAS or sort == NAMED and 2 * (c.get("before") or 0) >= c["cells"], sort == GREEN or sort in (NAMED, WAS) and c["green"] >= .3 * c["cells"]


def word(Q, said, R, now=False, say=say):
    """-> what pine_trail.py told reads, and the word; (None, None) while answers are wanted"""
    from eyes_eaves import standing
    asks = (Q or {}).get("asks", []); last = {x["ask"]: x["say"] for x in standing(said, "of")}; A = {a["crown"]: TO[last[a["id"]]] for a in asks if last.get(a["id"]) in TO}; left = len(asks) - len(A); say(f"THE OWNER ON THE CROWNS (docs/TWIN-TUNING.md 6.125): {len(asks)} shown, {len(A)} answered, {left} not yet.")
    if not A or left and not now:
        say("NO WORD YET: " + ("none was shown." if not asks else "it waits for the others; now=yes judges those that are answered.")); return None, None
    if {a["of"] for a in asks} != {Q["of"]}:
        raise SystemExit("crowns of two runs in one batch: nothing is told")
    sort = {a["id"]: a["group"] for a in R["ask"]}; of = {c["id"]: c for c in R["crowns"]}; E, N = [q for q, v in A.items() if v == "evergreen"], [q for q, v in A.items() if v in NOT]; who = {q: names(of[q], sort[q]) for q in A}
    say("  What they are: " + ", ".join(f"{k} {m}" for k in TO.values() if (m := sum(v == k for v in A.values()))) + ". Evergreen and bare together, cannot tell and the outline on the wrong thing count for no side.")
    say(f"  Of the {len(E)} told evergreen, named so by today's labeller {sum(who[q][0] for q in E)}, by the one before it {sum(who[q][1] for q in E)}, green {sum(who[q][2] for q in E)}. Of the {len(N)} told not to be (bare, ivy or moss, a bush), wrongly by today's {sum(who[q][0] for q in N)}, by the one before {sum(who[q][1] for q in N)}, green {sum(who[q][2] for q in N)}.")
    n = lambda *s: tuple(places([(of[q]["e"], of[q]["n"]) for q in m if sort[q] in s]) for m in (E, N)); w = rule(n)  # noqa: E731
    say(f"  ONE TREE CAN BE TWO CROWNS, so the word counts separate places, {ONE_PLACE} ft or more from each other: the {len(E)} evergreens stand in {n(*SORTS)[0]}, the {len(N)} others in {n(*SORTS)[1]}. By why each was picked, places evergreen / not: " + "; ".join("%s %d / %d" % (s, *n(s)) for s in SORTS) + f". Were the name no sign at all, as many would come by luck: the labeller before {100 * holds(n(WAS), n(NONE), n(NONE, GREEN))[1]:.0f} times in 100, green {100 * holds(n(GREEN), n(NONE), n(NONE, WAS))[1]:.0f}.")
    say(f"THE WORD: {w}. Next: {NEXT[w]}." + (f" ({left} were not answered.)" if left else "")); say("  The twelve were picked, four sorts of them: this is no share of the lot's trees. What follows is 6.123's own telling, beside it: on these crowns its word can only be NOT NAMED or NOT TOLD, for one of them at most was ever named, and the step to take is the one above."); return {str(q): v for q, v in A.items()}, w


def selftest(say=say):
    from itertools import product
    plain = lambda n: rule(lambda *s: tuple(sum(n[k][i] for k in s) for i in (0, 1)))  # noqa: E731      (every crown a tree of its own)
    full = {NAMED: (0, 1), WAS: (0, 4), GREEN: (0, 4), NONE: (0, 3)}; r = lambda **k: plain({**full, **{dict(named=NAMED, was=WAS, green=GREEN, none=NONE)[a]: b for a, b in k.items()}})  # noqa: E731
    for k, v in ((dict(was=(4, 0)), "THE OLDER IS RIGHT"), (dict(was=(3, 1)), "THE OLDER IS RIGHT"), (dict(was=(3, 1), none=(1, 2)), "A LESSON"), (dict(was=(3, 1), named=(1, 0)), "THE OLDER IS RIGHT"), (dict(was=(2, 2)), "THE PINES STAND ELSEWHERE"), (dict(was=(4, 0), green=(2, 2)), "THE OLDER IS RIGHT"), (dict(was=(4, 0), none=(1, 2), green=(2, 2)), "A LESSON"), (dict(green=(4, 0)), "GREEN IS RIGHT"), (dict(was=(4, 0), green=(4, 0)), "BOTH ARE RIGHT"), (dict(was=(3, 1), green=(4, 0)), "BOTH ARE RIGHT"), (dict(was=(3, 1), green=(3, 1)), "A LESSON"), (dict(was=(4, 0), green=(4, 0), none=(3, 0), named=(1, 0)), "A LESSON"),
                 (dict(was=(2, 2), green=(2, 2)), "A LESSON"), (dict(was=(2, 2), green=(1, 3), named=(1, 0)), "MIXED"), ({}, "THE PINES STAND ELSEWHERE"), (dict(was=(1, 0), green=(1, 1), none=(1, 1), named=(0, 0)), "NOT TOLD"), (dict(was=(3, 0), none=(0, 3), green=(4, 0)), "BOTH ARE RIGHT"), (dict(was=(3, 0), none=(0, 1), green=(0, 0)), "NOT TOLD"), (dict(was=(3, 0), none=(0, 2), green=(0, 0)), "MIXED")):
        assert r(**k) == v, (k, r(**k), v)
    S, all_, most = [NAMED] + [WAS] * 4 + [GREEN] * 4 + [NONE] * 3, (1, 4, 4, 3), {True: 0., False: 0.}       # every way the answers can fall, with any of the twelve told for no side and as many evergreens: how often a name that tells nothing is called right
    for t in product(*(range(v + 1) for v in all_)):
        by = {}
        for e in product(*(range(v + 1) for v in t)):
            by.setdefault(sum(e), [0, 0]); m = math.prod(math.comb(v, k) for v, k in zip(t, e)); by[sum(e)][0] += m; by[sum(e)][1] += m * ("RIGHT" in plain({s: (k, v - k) for s, k, v in zip(SORTS, e, t)}))
        most[t == all_] = max(most[t == all_], *(b / a for a, b in by.values()))
    assert .06 < most[True] < .065 and .0999 < most[False] < .1001, most; assert abs(luck(4, 4, 0, 3) - 1 / 35) < 1e-9 and luck(2, 2, 0, 0) == 1
    at = lambda *x: [(v * PT.FT, 0.) for v in x]; assert [places(at(*v)) for v in ((), (5,), (0, 29), (0, 31), (0, 20, 40), (0, 20, 40, 60), (0, 1, 2, 100))] == [0, 1, 1, 2, 2, 2, 2]  # noqa: E731
    assert all(s in open(PT.__file__).read() for s in SORTS) and set(TO.values()) | {"either"} == set(PT.WORDS_OF), "pine_trail.py has other words"
    R = dict(bad=[], ask=[dict(id=i, group=s) for i, s in enumerate(S)], crowns=[dict(id=i, e=40. * i, n=0., kind="NOT NAMED" if i else "DISPUTED", place="mixed", walks_for=int(not i), against=2, cells=100, evergreen=0, green=40 if s == GREEN else 5, before=60 if s == WAS else 0, dots={}) for i, s in enumerate(S)]); Q = dict(of="pn1", asks=[dict(id=f"q-{i}", crown=i, of="pn1") for i in range(12)]); one = lambda i, v, **m: dict(id=f"s{i}{v}", ask=f"q-{i}", say=v, of="pn1", **m)  # noqa: E731
    log = []; says = ["evergreen", *["evergreen"] * 4, "ivy", "bush", "bare", "cant", "bare", "outline", "both"]; J = dict(answers=[one(i, v) for i, v in enumerate(says)]); T, w = word(Q, J, R, say=log.append); assert T["0"] == "evergreen" and T["8"] == "cannot tell" and T["10"] == "wrong thing" and len(T) == 12 and w == "THE OLDER IS RIGHT" and "by today's labeller 1, by the one before it 4, green 0" in log[2] and "wrongly by today's 0, by the one before 0, green 3" in log[2], (T, w, log)
    got = PT.told(R, T, say=log.append); assert got["n"]["evergreen"] == 5 and got["n"]["either"] == 0 and got["word"] == "NOT NAMED", got
    J["answers"] = J["answers"][:-1]; assert word(Q, J, R, say=log.append) == (None, None) and "12 shown, 11 answered, 1 not yet" in log[-2]; T, w = word(Q, J, R, True, log.append); assert len(T) == 11 and w == "THE OLDER IS RIGHT" and "1 were not answered" in log[-2]
    J["answers"] += [dict(id="u", undo="s0evergreen")]; assert len(word(Q, J, R, True, log.append)[0]) == 10; assert word(dict(of="pn1", asks=[]), None, R, True, log.append) == (None, None) and word(Q, None, R, True, log.append) == (None, None); J = dict(answers=[one(i, v) for i, v in enumerate(says)]); near = dict(R, crowns=[dict(c, e=40. + c["id"]) if 1 <= c["id"] <= 4 else c for c in R["crowns"]]); assert word(Q, J, near, say=log.append)[1] != "THE OLDER IS RIGHT" and "the 5 evergreens stand in 2," in log[-3] and "before 1 / 0;" in log[-3], ("four crowns of one tree are one", log[-3:]); assert not any(len(v) > 889 for v in log) and max(map(len, NEXT.values())) < 400
    say(f"owner_pines: ok; every word on both sides of its number; a name that tells nothing is called right {100 * most[True]:.0f} times in 100 at the most when all twelve are told one way or the other, {100 * most[False]:.0f} when some are not, all ways counted; crowns of one tree count once; and what it writes is read by pine_trail.py told")


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if a[:1] != ["word"] or len(a) not in (4, 5) or a[4:] not in ([], ["--now"]):
        raise SystemExit(__doc__)
    J = lambda f: json.load(open(f)) if os.path.exists(f) else None; Q = J(os.path.join(a[1], "pines.json")); R = J(a[2])  # noqa: E731
    if not Q or not R or os.path.basename(a[2]) != f"pines-{Q['of']}.json":
        raise SystemExit("nothing was asked of the owner, or not of that run's crowns")
    T, _ = word(Q, J(os.path.join(a[1], "pines-said.json")), R, bool(a[4:]))
    if T:
        json.dump(T, open(a[3], "w"))


if __name__ == "__main__":
    main(sys.argv[1:])
