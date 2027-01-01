#!/usr/bin/env python3
"""
THE WORDS INSIDE old=, new= AND study= OF A MAP OF THE BENCH, ASKED BEFORE IT IS MADE (core session, 2027-01-01; docs/TWIN-TUNING.md 6.119 (14)). The tools pass over a word they do not know, so a mistyped one gave a map that was not the one asked for.

  python -I scan/tools/make_words.py old=<words> new=<words> study=<words>      silent and 0 where every word is read somewhere; else one plain line and 1

There is no list to keep up: a word is known where the bench's own files read it, that is, where it stands in quotes on a line of theirs that asks for such words. A new word written in those ways is known by itself. What comes after a word's = is its own tool's to judge.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASKS = dict(study=r"STUDY|_WORDS\b|\bARMS\b|_word\(|arm_of", old=r"TUNE_OLD|\bOLD\b|turnedBack\(|stepOn\(|\bhas\(|groundparts|number\(", new=r"TUNE_NEW|\bNEW\b|stepOn\(|\bhas\(|\bword\(|number\(|\bw\.includes\(")
QUOTED, WORD = re.compile(r"[\"'`]([^\"'`]*)[\"'`]"), re.compile(r"[a-z][a-z0-9-]*(=[a-z0-9.:-]*)?")


def known(at=HERE):
    """-> {old, new, study: the words the files there read}"""
    K = {k: set() for k in ASKS}; F = [*glob.glob(f"{at}/*.py"), *glob.glob(f"{at}/*.mjs"), *glob.glob(f"{at}/../lib/*.js")]; of = {k: re.compile(v) for k, v in ASKS.items()}
    for f in F:
        if re.search(r"(_yard|_selftest|make_words|fill_learnt)\.py$", f):      # (tests, some with mistyped ones on purpose)
            continue
        for l_ in open(f, errors="replace"):
            for k, r in of.items():
                if r.search(l_):
                    K[k] |= {t.split("=")[0] for q in QUOTED.findall(l_) if all(map(WORD.fullmatch, T := [t for t in re.split(r"[\s,]+", q) if t])) for t in T}      # (a string of such words alone: no prose)
                    if k != "study":      # (also as the notes beside them name it: TUNE_OLD=filltop)
                        K[k] |= set(re.findall(rf"TUNE_{k.upper()}[= `]+([a-z]+)", l_))
    K["old"] |= {w.replace("-", "") for w in K["study"]}; K["study"] |= {"default", "none"}; return K      # (a study word is turned back by its name without the hyphens: surfaces.py)


def odd(words, K):
    """words: {old, new, study: as given, by +} -> [(which, the word)] of those nobody reads"""
    return [(k, w) for k, v in words.items() for w in re.split(r"[+\s,]+", v) if w and w.split("=")[0] not in K[k]]


def main(a):
    W = dict(v.split("=", 1) for v in a if "=" in v); W = {k: v for k, v in W.items() if k in ASKS}
    if not any(W.values()):
        return 0
    for k, w in (bad := odd(W, known())):
        print(f"{k}={w}: no such word is read by the tools (make_words.py). NO MAP IS MADE")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
