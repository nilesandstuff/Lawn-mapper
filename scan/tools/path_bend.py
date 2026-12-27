#!/usr/bin/env python3
"""A WALK LAID WHOLE, THEN BENT BY ITS TIES AS MUCH AS A PHONE WANDERS AND NO MORE (core session, 2026-12-26; docs/TWIN-TUNING.md 6.75, WHAT FOLLOWS; photo_place.py's word bends, OFF).

photo_place.py lays a stretch of a lost walk as ONE stiff piece: a turn, a shift, a size. A phone's idea of which way it faces wanders, so its path bends, and a tie counts only within 4 ft of the stiff piece: where a walk
bends farther than that its own true ties are thrown out as wrong ones, and it stands 5 to 8 ft out saying it is sure. Here the piece, once found, is a chain of moments NODE seconds apart, each with a shift and a turn of its
own. Its size stays one, for the pictures are cast by it. What holds the chain:
  - THE PHONE'S OWN STEPS: from one moment to the next the place may slip and the turn may wander by what phones do in so many seconds (WANDER, WANDER_DEG), and a turn that has wandered turns every step after it. Nothing else lets two neighbours differ.
  - ITS TIES, let in ROUND BY ROUND: first those that agree with the stiff piece where more near by agree with it than do not; then every tie the bent path comes near, by how sure it is of itself THERE (GATE), and never one farther than
    FAR, the vote's own bar. So it grows out from where the ties agree, and what a path that wanders so could not have reached stays out: a thing like another, 5 ft along. One bunch alone is not let in: another near it in time has to be of its mind.
  - A WALK THAT STANDS WRONG IS NOT BELIEVED WHERE IT SPEAKS ALONE (refuted): where others speak beside it, more of its ties are out than in: then all of them go, and the path is grown again.
  - WHAT NO PHONE COULD HAVE COME TO IS OUT BEFORE ANY OF THAT (jury): ties that agree hand on hand along the walk are one group, however far it bends; a group that begins and ends with a leap from the rest is left out whole, the smaller first.
  - NO WALK AND NO ONE THING CARRIES IT ALONE (lean): how far off the path would be without each walk that ties it, and without each group no wider than one thing, is added to its doubt there; and so is how far it would move if what was left out were right.
  - NO TIE COUNTS TWICE: the ties of one bunch share one say, and the bunches of one spell of 10 s of the walk share one, for they hang on the same few photos. A walk that stands is itself out of place, by much the same for a minute (SLOW),
    so a hundred ties with it in that minute have that error whole.
HOW SURE IT IS, moment by moment, is what the solve leaves open: the wander since the nearest ties either way, those ties' own scatter, what the standing walks are out by, and what the size's doubt does over the distance. Where the ties fit worse than all that says, it is widened to fit.
Far from any tie (20 s and more, or past the ends) that word is good to a bend of about twice; at 2.5 times up to 1 moment in 10 there lies outside it, 1 to 3 in 100 of all that has a place.
WHAT IT CANNOT TELL: ties all of one mind and wrong by no more than a phone could have wandered, with too few beside them to say so: the last 40 s of a walk where two or three walks that stand are 3 to 5 ft out together and most true ties are gone (29 of 501 made-up walks so placed stood wrong, stiff 16 of 345); a fence
longer than ACROSS that moved, where most else changed too (9 of 9, stiff 10 of 10); and a walk of another lot tied by one thing 60 ft through like one here, let by by the vote (24 of 112 had a place, stiff 29). One walk 2.5 to 4 ft wrong among three or four, all along or by half: 0 of 280 stood wrong, stiff 5 of 247 (2026-12-27).
TIES THAT GO WRONG LITTLE BY LITTLE drag it more than the stiff piece, for that is what a wander looks like: true to 5 ft out over a walk's last 80 s, most true ties there gone, as a standing walk whose own heading bends would give: 10 of 58 so placed stood wrong, stiff 3 of 50; two such walks 14 of 62, stiff 5 of 39.
NOT TO BE CALLED WITHOUT photo_place.py's BARS (bending): by itself, where only two walks speak and one is 3 ft wrong, it takes a side, and a third to a half of the little it places lies outside its word.
A MOMENT IS DISPUTED where ties lie near it in time and every one of them says another place than the bent path has. Whoever asks gives it none.

Arrays in, arrays out; no file, no walk, no lot. The numbers come from how phones wander and from what stands in trail_start.py and walk_graph.py, each said beside it; what they do on made-up paths that bend 1, 1.7 and 2.5 times as much is in the self-test.
  path_bend.py --selftest
"""
import math
import os
import sys

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
import numpy as np  # noqa: E402

IN, FT = 39.3701, 3.28084
WANDER, WANDER_DEG = 2 * .65 / IN, 2 * .14      # m and degrees by the root of the seconds, the place an axis: twice photo_ties.py jury's (real paths by themselves .42 to .91 in and .10 to .18 degrees, docs/TWIN-TUNING.md 6.19). Twice, as photo_place.py has it: between
#                                 the 1 and the 2.5 times the made-up yards are bent by; what it costs at either end is measured below
NODE = 5.                       # s between the moments solved for (walk_graph.py: 4): in 5 s a path that bends 2.5 times turns by under a degree
SPELL = 10.                     # s: a bunch's length (trail_start.py ties_of)
SLOW = 60.                      # s: a walk that stands is out by the same over so long (walk_graph.py slow)
TIE, TIE_DEG = .15, 2.          # m an axis, degrees: how far one say may be out by itself (trail_start.py settle's own, 6 in and 2 degrees)
FAR, TURN = 1.2, 7.             # m, degrees: the vote's own TOL and TURN: no tie farther than this from the bent path is ever let in
GATE = 2.5                      # times what the path and the tie are unsure by (photo_ties.py jury's)
MIND = .5                       # m: bunches so near one another are of one mind (second_look.py MIND); and nearer the path than this no tie is kept out
ACROSS = 13.7                   # m, 45 ft: one thing alike or moved is taken to be no wider (second_look.py WIDE: two bunches at each of two places so far apart)
OTHER = .5                      # another reading with so great a share of a group's spells is set against the whole of it (trail_start.py OTHER, the vote's bar on another place)
NEAR_S = 15.                    # s: a tie so near a moment speaks of it (a phone wanders 2.5 in and half a degree in that time)
GIVE = 9.                       # a tie so many times its own doubt off, squared, has a quarter of its say (walk_graph.py's photo ties)
ROUNDS, TURNS = 60, 8           # only stops: of letting ties in, and of one solve
spin = lambda p, a: np.stack([p[..., 0] * np.cos(a) - p[..., 1] * np.sin(a), p[..., 0] * np.sin(a) + p[..., 1] * np.cos(a)], -1)  # noqa: E731
wrap = lambda a: (np.asarray(a) + np.pi) % (2 * np.pi) - np.pi  # noqa: E731
side = lambda v: np.stack([-v[..., 1], v[..., 0]], -1)  # noqa: E731


def radius(C):
    """The circle that holds 95 in 100, of a place unsure by C (n,2,2)"""
    e = np.sqrt(np.maximum(np.linalg.eigvalsh(C), 0)); return np.hypot(1.96 * e[:, 1], 1.47 * e[:, 0])


class Bent:
    """t, cs: the stretch's path (seconds; metres, its size in them), start: (turn, x, y) of the stiff piece. T: its ties, one at least: t (s), P (its own spot, in the same metres), X (where the others have it), q (its turn by each), bunch, own (what the tie itself is unsure by: m an axis, its turn),
    who (the walk that says it), owe (a number for that one and the minute of it), sd (m an axis, what that one is unsure by there). doubt: of the size, a share. wander: times WANDER"""
    def __init__(s, t, cs, start, T, doubt=0., wander=1.):
        s.t, s.cs, s.T, s.doubt = np.asarray(t, float), np.asarray(cs, float), T, doubt; s.th, s.d = float(start[0]), np.array(start[1:3], float); n = max(2, int(math.ceil((s.t[-1] - s.t[0]) / NODE)) + 1); s.tn = np.linspace(s.t[0], max(s.t[-1], s.t[0] + .1), n); s.n = n
        s.v = np.array([WANDER * wander] * 2 + [math.radians(WANDER_DEG) * wander]) ** 2 * (s.tn[1] - s.tn[0]); s.step = np.diff(spin(s.own(s.tn), s.th), axis=0); s.x = np.zeros((n, 3)); s.C = None
        s.j, s.f = s.at(T["t"]); s.arm = T["P"] - s.own(T["t"]); s.var = TIE ** 2 + T["sd"] ** 2; s.spell = np.floor(T["t"] / SPELL).astype(int)

    def own(s, t):
        return np.stack([np.interp(t, s.t, s.cs[:, c]) for c in (0, 1)], 1)

    def at(s, t):
        f = np.clip((np.asarray(t, float) - s.tn[0]) / (s.tn[1] - s.tn[0]), 0, s.n - 1 - 1e-9); j = f.astype(int); return j, f - j

    def place(s, t):
        """-> (n,3) turn, x, y of the bent path at these seconds: a spot of the session seen then, spun and shifted by it"""
        j, f = s.at(t); x = s.x[j] * (1 - f)[:, None] + s.x[j + 1] * f[:, None]; o = s.own(t); th = s.th + x[:, 2]; return np.c_[th, spin(o, s.th) + s.d + x[:, :2] - spin(o, th)]

    def misses(s):
        """Each tie: where the others have its spot less where the bent path has it; its turn less the path's"""
        M = s.place(s.T["t"]); return s.T["X"] - spin(s.T["P"], M[:, 0]) - M[:, 1:], wrap(s.T["q"] - M[:, 0])

    def says(s, m):
        """What each tie let in has to say: one to a spell, shared by its bunches, and one bunch's by its ties"""
        w = np.zeros(len(m)); i = np.flatnonzero(m)
        if len(i):
            u, b, n = np.unique(s.T["bunch"][i], return_inverse=True, return_counts=True); b = b.ravel(); k = np.unique(np.c_[s.spell[i], u[b]], axis=0); c = np.unique(k[:, 0], return_counts=True); w[i] = 1 / n[b] / c[1][np.searchsorted(c[0], s.spell[i])]
        return w

    def solve(s, m, sure=True, firm=0):
        """The path by the ties let in (m). sure: and how sure it is of itself. firm: so many goes first with none of them doubted (lean: what if they were right?)"""
        import scipy.sparse as sp
        from scipy.linalg import cho_solve_banded, cholesky_banded
        N, w = 3 * s.n, s.says(m); i = np.flatnonzero(m); j, f, a = s.j[i], s.f[i], s.arm[i]; k = np.arange(s.n - 1); one = np.ones(s.n - 1); sr2 = math.radians(TIE_DEG) ** 2
        for r in range(TURNS + firm):
            e, q = s.misses(); chi = (e[i] ** 2).sum(1) / s.var[i] + q[i] ** 2 / sr2; g = w[i] / (1 + chi / GIVE) ** 2 if r >= firm else w[i]; x = s.x; mid = (x[1:, 2] + x[:-1, 2]) / 2; go = spin(s.step, mid); slip = np.c_[np.diff(x[:, :2], axis=0) - go + s.step, np.diff(x[:, 2])]; turn = side(go) / 2; arm = side(spin(a, s.th + x[j, 2] * (1 - f) + x[j + 1, 2] * f)); R, C, V, res, W = [], [], [], [], []; base = 0

            def put(cols, vals, r_, w_):
                nonlocal base
                n = len(r_); R.extend([base + np.arange(n)] * len(cols)); C.extend(cols); V.extend(vals); res.append(r_); W.append(np.broadcast_to(w_, n)); base += n
            for c in (0, 1):                                # (the phone's steps: a turn that has wandered turns the step)
                put([3 * k + 3 + c, 3 * k + c, 3 * k + 2, 3 * k + 5], [one, -one, -turn[:, c], -turn[:, c]], -slip[:, c], 1 / s.v[c])
            put([3 * k + 5, 3 * k + 2], [one, -one], -slip[:, 2], 1 / s.v[2])
            for c in (0, 1):
                put([3 * j + c, 3 * j + 3 + c, 3 * j + 2, 3 * j + 5], [1 - f, f, (1 - f) * arm[:, c], f * arm[:, c]], e[i, c], g / s.var[i])
            put([3 * j + 2, 3 * j + 5], [1 - f, f], q[i], g / sr2)
            put([np.arange(N)], [np.ones(N)], -x.ravel(), 1e-4)      # (100 m, 57 degrees: nothing, but that the sums can be done)
            J = sp.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), (base, N)); W = np.concatenate(W); A = (J.T @ sp.diags(W) @ J).tocoo(); B = np.zeros((6, N)); u = A.row >= A.col; B[A.row[u] - A.col[u], A.col[u]] = A.data[u]; L = (cholesky_banded(B, lower=True), True)
            dx = cho_solve_banded(L, J.T @ (W * np.concatenate(res))).reshape(-1, 3); s.x = x + dx
            if np.abs(dx).max() < 1e-4 and r >= firm:
                break
        s.w, s.good = np.zeros(len(m)), np.zeros(len(m)); s.w[i] = g; s.good[i] = chi
        if not sure:
            return s
        # HOW SURE. Its own: the steps and the ties, widened where they fit worse than they should (one say is three numbers). Beside it, whole and not made less by being asked often: what the size may be out by, and each standing walk, a minute at a time
        e, q = s.misses(); fit = (g * (e[i] ** 2).sum(1) / s.var[i]).sum() + (g * q[i] ** 2 / sr2).sum() + (slip ** 2 / s.v).sum(); s.wide = max(1., math.sqrt(fit / max(1., 3 * float(g.sum()) - 3))); s.own_ = cho_solve_banded(L, np.eye(N)) * s.wide ** 2
        y = np.zeros(base); n1 = s.n - 1; y[:2 * n1] = -(go.T.ravel()); y[3 * n1:3 * n1 + 2 * len(i)] = spin(a, s.th + x[j, 2] * (1 - f) + x[j + 1, 2] * f).T.ravel(); s.size_ = cho_solve_banded(L, J.T @ (W * y)) * s.doubt
        u, o = np.unique(s.T["owe"][i], return_inverse=True); o = o.ravel(); Y = np.zeros((base, 2 * len(u)))
        for c in (0, 1):
            Y[3 * n1 + c * len(i) + np.arange(len(i)), 2 * o + c] = s.T["sd"][i]
        s.owed = cho_solve_banded(L, J.T @ (W[:, None] * Y)) if len(u) else np.zeros((N, 0)); return s

    def unsure(s, t, apart=False):
        """The place at these seconds -> (n,2,2); apart: its own, the size's, the standing walks', each"""
        j, f = s.at(t); H = [3 * j[:, None] + np.array([0, 1]), 3 * j[:, None] + np.array([3, 4])]; g = [(1 - f), f]; own = sum(g[a][:, None, None] * g[b][:, None, None] * s.own_[H[a][:, :, None], H[b][:, None, :]] for a in (0, 1) for b in (0, 1))
        z = sum(g[a][:, None] * s.size_[H[a]] for a in (0, 1)); o = sum(g[a][:, None, None] * s.owed[H[a]] for a in (0, 1)); C = (own, z[:, :, None] * z[:, None, :], np.einsum("nic,njc->nij", o, o)); return C if apart else sum(C)

    def radius(s, t):
        """The circle that holds the place at these seconds 95 times in 100, m"""
        return np.sqrt((s.terms(t) ** 2).sum(1))

    def terms(s, t):
        """That circle's four parts, m (n,4): its own ties and the wander between them; the size; the walks that stand; what one walk or one thing carries alone (lean)"""
        j, f = s.at(t); return np.c_[[radius(C) for C in s.unsure(t, True)] + [s.lean_[j] * (1 - f) + s.lean_[j + 1] * f]].T

    def gate(s):
        """How near the bent path a tie has to lie to be let in"""
        return np.clip(GATE * np.sqrt(np.trace(s.unsure(s.T["t"]), axis1=1, axis2=2) / 2 + s.var), MIND, FAR)

    def company(s, e):
        """Which ties have another bunch near them in time that is of their mind"""
        u, b = np.unique(s.T["bunch"], return_inverse=True); b = b.ravel(); mid = np.array([np.r_[np.median(e[b == k], 0), np.median(s.T["t"][b == k])] for k in range(len(u))]).reshape(-1, 3); y = (np.linalg.norm(mid[:, None, :2] - mid[None, :, :2], axis=2) < MIND) & (np.abs(mid[:, None, 2] - mid[None, :, 2]) < NEAR_S); np.fill_diagonal(y, False); return y.any(1)[b]

    def jury(s, out):
        """WHICH TIES A PATH THAT WANDERS AS PHONES DO COULD NOT HAVE COME TO from those beside them (as photo_ties.py jury asks the ties of two walks; here of all the walks that stand together). Each bunch says where the phone was. Two of them near in time agree, or say places
        the phone could not have been at one after the other. Those that agree hand on hand are one group, however far it bends as it goes: so a true bend is one, and what a thing like another says, which begins and ends with a leap, is a group of its own. The group most is said
        against goes first, by the spells it holds, and the rest are asked again. (s.apart: which groups say places no phone could have been at one after the other however long lay between: too long a word to be thrown out by, and doubt for lean.) out: ties that are out already, and have no say. -> the ties barred"""
        s.of, s.groups, s.apart, s.spells, bar = np.full(len(out), -1), (0, 0), np.zeros((0, 0), bool), np.zeros(0), np.zeros(len(out), bool); on = np.flatnonzero(~out)
        if not len(on):
            return bar
        T = {k: v[on] for k, v in s.T.items()}; u, b = np.unique(T["bunch"], return_inverse=True); b = b.ravel(); n = len(u); t, th, p, at, var, vq, owe, sd = (np.zeros((n, k)) if k > 1 else np.zeros(n) for k in (1, 1, 2, 2, 1, 1, 1, 1))
        for k in range(n):
            i = np.flatnonzero(b == k); t[k] = np.median(T["t"][i]); q0 = T["q"][i[0]]; th[k] = q0 + np.median(wrap(T["q"][i] - q0)); at[k] = s.own(t[k:k + 1])[0]; p[k] = np.median(T["X"][i] - spin(T["P"][i] - at[k], th[k]), 0); vq[k] = np.median(T["own"][i, 1]) ** 2
            var[k] = np.median(T["own"][i, 0]) ** 2 + vq[k] * np.median(((T["P"][i] - at[k]) ** 2).sum(1)); owe[k], sd[k] = T["owe"][i[0]], T["sd"][i[0]]
        dt = np.abs(t[:, None] - t); go = at[None] - at[:, None]; L2 = (go ** 2).sum(-1); dq = wrap(th[None] - th[:, None]); e = np.linalg.norm(p[None] - p[:, None] - spin(go, th[:, None] + dq / 2), axis=-1); w, wq = WANDER ** 2, math.radians(WANDER_DEG) ** 2
        far = GATE * np.sqrt(var[:, None] + var + dt * (w + wq * L2 / 12) + L2 * (vq[:, None] + vq) / 4 + np.where(owe[:, None] == owe, 0, sd[:, None] ** 2 + sd ** 2)); can = (dt < 2 * SPELL) & (1.5 * far < FAR); np.fill_diagonal(can, False); yes, no = can & (e < far), can & (e > 1.5 * far)
        g = np.arange(n)
        for i, j in np.argwhere(np.triu(yes)):
            a, c = g[i], g[j]; g[g == c] = a
        g = np.unique(g, return_inverse=True)[1].ravel(); k = g.max() + 1; sp = [np.unique(np.floor(t[g == x] / SPELL)) for x in range(k)]; big = np.array([len(x) + (g == i).sum() / 1e3 for i, x in enumerate(sp)]); A = np.zeros((k, k), bool); i, j = np.nonzero(no); A[g[i], g[j]] = True; np.fill_diagonal(A, False); inn = np.ones(k, bool); s.apart, s.spells = np.zeros((k, k), bool), np.array([len(x) for x in sp]); i, j = np.nonzero(e > 1.5 * far); s.apart[g[i], g[j]] = True
        while True:
            v = np.where(inn, (A & inn) @ big - big, -1); x = int(v.argmax())
            if v[x] <= 0 or not (A[x] & inn).any():
                break
            inn[x] = False
        s.groups, s.of[on], bar[on] = (k, int((~inn).sum())), g[b], ~inn[g][b]; return bar

    def lean(s):
        """WHAT WOULD MOVE IT IF ONE THING WERE OTHERWISE, moment by moment: doubt like any other, and never less for being asked often.
          - WITHOUT ONE WALK that ties it, for a walk may stand feet wrong and say it is sure to an inch; WITHOUT ONE THING, a group of ties (jury) that lie within ACROSS of one another: it may have been moved, or be one like it; and without a wider one that groups of as many spells stand apart from. The ties are then judged afresh (settle): what was out only because that one spoke against it comes in, a walk not believed on the word of one other too. (One that two others spoke against stays out.)
          - WITH WHAT WAS LEFT OUT BELIEVED, in place of the ties beside it: a group of two spells or more, or a walk that was refuted. Which of two that say different places is right the path cannot tell by which it came to first.
        What has others about it, of one mind with it, moves nothing. Where nothing is left without it there is nothing to set beside it: that is `one` and the bars whoever asks has (photo_place.py bending). -> m at each node, the most of any"""
        T, on, x = s.T, s.on, s.x.copy(); keep, far = dict(s.__dict__), np.zeros(s.n); less, more = [on & (T["who"] == w) for w in np.unique(T["who"][on])], []
        for k in np.unique(s.of[on & (s.of >= 0)]):
            i = np.flatnonzero(on & (s.of == k)); less += [on & (s.of == k)] if not wide(T["X"][i], T["bunch"][i]) or s.apart[k] @ s.spells >= s.spells[k] else []
        e, q = s.misses(); m = s.like(e, q, FAR); s.x = 0 * x; e, q = s.misses(); m |= s.like(e, q, FAR); m &= ~on      # (none that neither the stiff piece nor the bent path came near: a thing like another 12 ft along is no other reading of THIS place)
        for g, k in [(m & (s.of == k), k) for k in np.unique(s.of[m])] + [(m & (T["who"] == w), -1) for w in s.no]:
            if len(np.unique(T["bunch"][g])) > 1:
                more += [on & (count(T["t"], T["t"], T["bunch"], g) == 0) & ~np.isin(s.of, np.flatnonzero(s.apart[k] & (s.spells[k] >= OTHER * s.spells)) if k >= 0 else []) | g]
        hard = np.isin(T["who"], [w for w, k in s.no.items() if k > 1])
        for g in less:
            if s.settle(hard | g):
                far = np.maximum(far, np.linalg.norm(s.x[:, :2] - x[:, :2], axis=1))
        for g in more:
            s.x = x.copy(); s.solve(g, False, firm=2); far = np.maximum(far, np.linalg.norm(s.x[:, :2] - x[:, :2], axis=1))
        s.__dict__.update(keep); s.x, s.lean_ = x, far

    def refuted(s, bar):
        """THE WALK MOST SAID AGAINST, OR NONE: where a tie of another walk is let in near in time, are a walk's own bunches in, or out? One with two or more out, and more out than in, does not stand where it says: then it is not believed where it speaks alone either. -> who, how many others say so"""
        T, k, best = s.T, ~bar, None
        for w in np.unique(T["who"][s.on]) if s.on.any() else ():
            m = k & (T["who"] == w); o = np.sort(T["t"][s.on & (T["who"] != w)]); i = np.searchsorted(o, T["t"][m] - NEAR_S), np.searchsorted(o, T["t"][m] + NEAR_S); beside = i[1] > i[0]; b, on = T["bunch"][m][beside], s.near[m][beside]; yes = len(np.unique(b[on])); no = len(np.setdiff1d(b, b[on]))
            if no > max(1, yes) and (best is None or no - yes > best[0]):
                best = (no - yes, w, len(np.unique(T["who"][s.on & (count(T["t"], T["t"][m], T["bunch"][m], np.ones(m.sum(), bool)) > 0) & (T["who"] != w)])))
        return best and best[1:]

    def settle(s, out):
        """From the stiff piece, by all ties but these: grown, and grown again without each walk not believed (s.no: how many others speak against each) -> whether it has a tie"""
        s.no = {}
        while True:
            s.x = np.zeros((s.n, 3)); some = s.let_in(s.jury(out) | out); w = s.refuted(out)
            if w is None or (out | (s.T["who"] == w[0])).all():
                return some
            s.no[int(w[0])] = w[1]; out = out | (s.T["who"] == w[0])

    def grow(s):
        """-> itself, bent; s.on: the ties let in; s.near: those that lie near it, let in or not; s.rounds; s.no: the walks not believed"""
        s.settle(np.zeros(len(s.T["t"]), bool)); s.lean(); return s

    def like(s, e, q, far):
        return (np.linalg.norm(e, axis=1) < far) & (np.abs(np.degrees(q)) < TURN)

    def let_in(s, bar):
        """Round by round, those not barred -> whether there was one to begin with"""
        e, q = s.misses(); yes = ~bar & s.like(e, q, FAR); s.on = s.near = yes; s.rounds = 0
        if not yes.any():
            return False
        m = yes & (count(s.T["t"], s.T["t"], s.T["bunch"], yes) > count(s.T["t"], s.T["t"], s.T["bunch"], ~yes)); m = m if m.any() else yes; been = set()
        for s.rounds in range(1, ROUNDS + 1):
            s.solve(m); e, q = s.misses(); near = ~bar & s.like(e, q, s.gate()); new = near & s.company(e)
            if not new.any() or (new == m).all() or new.tobytes() in been:      # (one that goes round in a ring stays where it is)
                break
            been.add(new.tobytes()); m = new
        s.on, s.near = m, near; return True

    def disputed(s, t):
        """Which of these seconds have ties near, and none of them that says this place"""
        return disputed(t, s.T["t"], s.T["bunch"], s.near)


def wide(X, bunch):
    """Do these ties lie over more than one thing: two bunches at each of two places ACROSS apart (second_look.py judged's own way)?"""
    Y = X - np.median(X, 0); y = Y @ np.linalg.svd(Y, full_matrices=False)[2][0] if len(X) > 1 else np.zeros(1); return max((min(len(np.unique(bunch[y <= c])), len(np.unique(bunch[y >= c + ACROSS]))) for c in y), default=0) > 1


def count(t, at, bunch, m):
    """How many bunches of the ties m lie near each of these seconds"""
    out = np.zeros(len(t), int); at, bunch = at[m], bunch[m]
    for b in np.unique(bunch):
        x = np.sort(at[bunch == b]); i = np.searchsorted(x, np.asarray(t) - NEAR_S), np.searchsorted(x, np.asarray(t) + NEAR_S); out += i[1] > i[0]
    return out


def disputed(t, at, bunch, agree):
    """A MOMENT WHOSE TIES NEAR IN TIME ALL SAY ANOTHER PLACE, and none agrees. t: the moments; at, bunch, agree: the ties' seconds, bunches, and whether each says this place"""
    t = np.asarray(t, float); return (count(t, at, bunch, ~agree) > 0) & (count(t, at, bunch, agree) == 0)


# ---------------------------------------------------------------- the self-test

def _phone(r, bend, mins=8., back=True):
    """A walk about a lot, and what its phone made of it: the place slips .65 in and the turn .14 degrees by the root of a second, `bend` times as much, and come back in 200 and 50 s as walk_graph.py _walk's do (back: or never). -> t, the phone's path, where it truly was, its true turn"""
    dt = .2; t = np.arange(0, mins * 60, dt); n = len(t); slow = lambda sd, tau: _slow(r, n, dt, sd, tau) if back else np.cumsum(r.normal(0, sd * math.sqrt(2 * dt / tau), n))  # noqa: E731
    a = r.uniform(0, 6.28) + .75 * t / 13; R = 13.5 + 5.5 * np.sin(t / r.uniform(28, 45) + r.uniform(0, 6)); X = np.stack([R * np.cos(a), .92 * R * np.sin(a)], 1); y = np.radians(slow(.7 * bend, 50.)); e = np.stack([slow(6.5 * bend / IN, 200.) for _ in "xy"], 1)
    turn = r.uniform(-3, 3); step = spin(np.diff(X, axis=0), y[1:]); C = np.r_[np.zeros((1, 2)), np.cumsum(step, 0)] + e; return t, spin(C, turn), X, -(turn + y)


def _slow(r, n, dt, sd, tau):
    a = math.exp(-dt / tau); x = np.empty(n); x[0] = r.normal(0, sd); z = r.normal(0, sd * math.sqrt(1 - a * a), n)
    for i in range(1, n):
        x[i] = a * x[i - 1] + z[i]
    return x


def _ties(r, t, C, X, th, spells=.4, walks=4, sd=.05, wild=.03, thing=None, off=None, run=None):
    """Ties of a lost walk with four that stand, each of those out by sd an axis, the same for a minute. spells: the share of its 10 s that hold any. thing: (m through, (x, y) m, walks): what it saw of one thing that wide, each time it came by, so many of
    those walks say stands so far off (a thing moved, or one like it); of the others there is no word: with them it shares nothing of it. off: {walk: (x, y) m}: one that stands so far wrong. run: (s from its end, (x, y) m, walks): there 7 in 10 of its true ties
    are gone, and each of those walks says a place so far off, bunch after bunch"""
    c = X[r.integers(len(X))]; out = {k: [] for k in ("t", "P", "X", "q", "bunch", "who", "owe", "sd", "own", "bad")}; err = {}
    for k in range(int(t[-1] // SPELL)):
        for w in range(walks):
            u = k * SPELL + SPELL / 2; late = run and u > t[-1] - run[0]; by = thing and np.linalg.norm(X[int(u / (t[1] - t[0]))] - c) < thing[0] / 2; true = r.uniform() < spells * .5 * (.3 if late else 1.)
            for miss, is_ in ([] if not true or by and w >= thing[2] else [(thing[1], 1)] if by else [((off or {}).get(w, (0., 0.)), int(w in (off or {})))]) + ([(tuple(r.uniform(-4, 4, 2)), 1)] if r.uniform() < wild else []) + ([(run[1], 2)] if late and w < run[2] else []):
                owe = w * 1000 + int(u // SLOW) + 7 * w; z = err.setdefault(owe, r.normal(0, sd, 2)); mid = r.uniform(-2, 2, 2); n = r.integers(1, 6)
                for _ in range(n):
                    i = min(len(t) - 1, int((k * SPELL + r.uniform(0, SPELL)) / (t[1] - t[0]))); eye = X[i] + mid + r.normal(0, .5, 2)
                    for key, v in zip(out, (t[i], C[i] + spin(eye - X[i], -th[i]) + r.normal(0, 1.3 / IN, 2), eye + z + np.array(miss), wrap(th[i] + r.normal(0, .012)), k * 100 + w * 10 + is_, w, owe, sd, (1.3 / IN, .012), is_)):
                        out[key].append(v)
    return {k: np.array(v, float if k not in ("bunch", "who", "owe", "bad") else int).reshape(len(v), *((2,) if k in ("P", "X", "own") else ())) for k, v in out.items()}


def _stiff(T):
    """The one piece most ties agree with (trail_start.py vote, in short): every tie a whole placing, the one most bunches lie near, made better on those"""
    best = None
    for i in range(0, len(T["t"]), max(1, len(T["t"]) // 200)):
        m = np.linalg.norm(spin(T["P"], T["q"][i]) + T["X"][i] - spin(T["P"][i], T["q"][i]) - T["X"], axis=1) < FAR; n = len(np.unique(T["bunch"][m])); best = (n, m) if best is None or n > best[0] else best
    m = best[1]
    for _ in range(8):
        a, b = T["P"][m], T["X"][m]; A, B = a - a.mean(0), b - b.mean(0); q = math.atan2((A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0]).sum(), (A * B).sum()); d = b.mean(0) - spin(a.mean(0), q); m = np.linalg.norm(spin(T["P"], q) + d - T["X"], axis=1) < FAR
    return (q, *d)


def _try(seed, bend, **how):
    """-> the walk bent, moments 5 s apart: how far the stiff piece and the bent path stand from the truth there, what the bent one says, whether disputed"""
    r = np.random.default_rng(seed); t, C, X, th = _phone(r, bend, back=how.pop("back", True)); T = _ties(r, t, C, X, th, **how); g = _stiff(T); b = Bent(t, C, g, T, .005).grow(); i = np.arange(12, len(t), 25); M = b.place(t[i])
    return b, t[i], np.linalg.norm(spin(C[i], g[0]) + g[1:] - X[i], axis=1), np.linalg.norm(spin(C[i], M[:, 0]) + M[:, 1:] - X[i], axis=1), b.radius(t[i]), b.disputed(t[i])


def selftest():
    """Made-up paths that bend as much as walk_graph.py's, 1.7 and 2.5 times, their truth known. What is asked: better than the stiff piece, over 3 ft hardly ever where it has a place, and as good as its word at every bend; and that nothing of one mind drags it off"""
    import time
    t0 = time.time(); f = lambda v: " / ".join(f"{x * IN:.1f}" for x in np.percentile(v, (50, 80, 95)))  # noqa: E731
    # 1. HOW WELL, by how much it bends and how many ties there are
    for bend in (1., 1.7, 2.5):
        for name, how in (("ties in two spells of three", dict(spells=.6)), ("in one of five", dict(spells=.12)), ("wandering off and never coming back", dict(spells=.3, back=False))):
            a, b, e, no = (np.concatenate(v) for v in zip(*(_try(s, bend, **how)[2:] for s in range(10)))); ok = ~no & (e < .914); true = float(np.percentile(b[ok] / e[ok], 95))
            print(f"  bends {bend}, {name}: stiff {f(a)} in off; bent {f(b[ok])} for the {100 * ok.mean():.0f}% that has a place, {100 * (b[ok] > .914).mean():.1f}% of it over 3 ft; true over said at 95% {true:.2f}", flush=True)
            assert np.percentile(b[ok], 80) < .6 * np.percentile(a, 80) and (b[ok] > .914).mean() < .01 and true < 1 and ok.mean() > .1
    # 2. A THING MOVED, OR ONE LIKE IT, seen each time it came by, all of one mind: held out or given no place, where the stiff piece is itself no worse than 3 ft
    row = lambda m: max((len(x) for x in "".join("x" if v else " " for v in m).split()), default=0); n = bad = 0  # noqa: E731
    for bend in (1., 1.7, 2.5):
        for ft in (3., 5., 8.):
            for wide in (20., 40.):
                for s in range(4):
                    _, _, a, b, e, no = _try(s + 700, bend, spells=.6, thing=(wide / FT, (0., ft / FT), 2)); g = np.median(a) < .914; n += g; bad += g and row((b > .914) & ~no & (e < .914)) >= 4      # (20 s, 50 ft walked)
    assert n > 40 and bad <= .03 * n, (bad, n)
    # 2b. WALKS THAT STAND WRONG: one of four all along; and two of them over the last minute, where 7 in 10 of the true ties are gone: what the path is told there it does not believe, or says it is unsure
    drawn = {}
    for name, how in (("one of the four walks 3 ft wrong", dict(spells=.6, off={2: (2 / FT, 2.24 / FT)})), ("two of them 4 ft wrong for the last minute", dict(spells=.6, run=(60., (2.4 / FT, 3.2 / FT), 2)))):
        R = [_try(s + 900, bend, **how) for bend in (1., 1.7) for s in range(12)]; ok = [~x[5] & (x[4] < .914) for x in R]; long = sum(row((x[3] > .914) & k) >= 4 for x, k in zip(R, ok)); out = np.concatenate([(x[3] > x[4])[k] for x, k in zip(R, ok)]).mean()
        drawn[name] = f"{name}: {100 * np.mean([k.mean() for k in ok]):.0f}% has a place, {100 * out:.1f}% of it farther off than it says, 50 ft in a row over 3 ft in {long} of {len(R)}"; assert long <= .1 * len(R) and out < .05 and np.mean([k.mean() for k in ok]) > .4, drawn[name]
    # 3. NO TIE COUNTS TWICE: each said three times over, and the answer and its doubt are the same
    r = np.random.default_rng(3); t, C, X, th = _phone(r, 1.7); T = _ties(r, t, C, X, th, .4); go = lambda T, **k: Bent(t, C, _stiff(T), T, .005, **k).grow(); one, u = go(T), np.arange(5., t[-1], 20.); three = go({k: np.concatenate([v] * 3) for k, v in T.items()})  # noqa: E731
    assert np.abs(one.place(u) - three.place(u)).max() < .02 and np.abs(one.radius(u) - three.radius(u)).max() < .03
    # (and a walk out by 15 in all along is out by it whole however often it is asked: by it alone nothing is sure to 3 ft. Taken for another error every minute it would come out less)
    k = T["who"] == 0; lone = {x: v[k] for x, v in T.items()} | dict(sd=np.full(k.sum(), 15 / IN)); once, each = (radius(go(v).unsure(u, True)[2]) for v in (lone | dict(owe=np.zeros(k.sum(), int)), lone)); assert once.min() > .92 > .87 > each.max(), (once.min(), each.max())
    # 4. WHERE NOTHING SAYS, IT IS UNSURE, the more the longer; and what lies near in time and says another place, alone, is a dispute
    m = np.abs(T["t"] - 240) > 60; gap = go({k: v[m] for k, v in T.items()}); assert gap.radius(np.array([240.]))[0] > 1.3 * gap.radius(np.array([190.]))[0] and not gap.disputed(np.array([240.]))[0]
    k = np.abs(T["t"] - 240) < 30; lie = {x: v.copy() for x, v in T.items()}; lie["X"][k] += [2.6, 0]; b = go(lie); assert b.disputed(np.array([240.]))[0] and not one.disputed(np.array([240.]))[0]
    # 5. A PATH THAT DOES NOT BEND, AND ONE TIE A SPELL AT MOST: it stays where the stiff piece has it
    r = np.random.default_rng(4); t, C, X, th = _phone(r, 0.); T = _ties(r, t, C, X, th, .4, wild=0.); b = Bent(t, C, _stiff(T), T, .005).grow(); i = np.arange(0, len(t), 25); M = b.place(t[i]); assert np.percentile(np.linalg.norm(spin(C[i], M[:, 0]) + M[:, 1:] - X[i], axis=1), 95) < .15
    print(f"  a thing moved or alike 3, 5 and 8 ft off, 20 and 40 ft through: 50 ft in a row over 3 ft off in {bad} walks of {n}; ties said three times over change nothing"); print(f"  {'; '.join(drawn.values())}; {time.time() - t0:.0f} s"); print("path_bend: ok"); return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    print(__doc__); sys.exit(1)
