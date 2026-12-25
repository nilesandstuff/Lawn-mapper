"""
OUR READING OF AN AERIAL FLIGHT HELD AGAINST A LASER THAT DROVE UNDER THE SAME BARE TREES (core session, 2026-12-25; docs/TWIN-TUNING.md 6.63, 6.64). The owner: "I really just want you to
tune the AR, and lidar in leaf off." Philadelphia's drone (lidar_public.py) sees roofs, ground and crown tops from above; it sees trunks, crown undersides and low branches worst, and those are
what a low sun shines through. The NCLT set (University of Michigan, North Campus; Open Database License) is a small robot with a 32-beam laser 1.2 m up, driven at walking pace over lawns and
under trees on 27 days. Two bare days without snow, 17 November and 1 December 2012, are held against USGS's flight of 22 April 2017 (3 to 7 points a square metre there).

  python -I lidar_nclt.py pull <work> <day> < <day>_vel.tar.gz    the packets driven inside the windows, unpacked as they stream (13 to 16 GB a day; nothing of it is kept but the windows)
  python -I lidar_nclt.py aerial <work>                           USGS's points over the windows, as lidar-public.mjs reads them
  python -I lidar_nclt.py lay <work> <window>                     each day's scans laid on one another and on the aerial ground and roofs; what is left over is said
  python -I lidar_nclt.py days <work> <window>                    the two days held to each other, as laid and had each been set on the walls alone
  python -I lidar_nclt.py build <work> <window> [ownground]       the shade map's own reading (public/shade), as it stands or on a copy with the change below: <work>/site_A, <work>/ownground_A
                                                                  (with the summer photo if <work>/box_A.json.green.f32 is there; lidar-public.mjs build ... --green yes makes it)
  python -I lidar_nclt.py compare <work> <window>                 the site's reading, and every other one built, against the ground laser
  python -I lidar_nclt.py selftest

<work> must hold groundtruth_<day>.csv first. Where to fetch: robots.engin.umich.edu/nclt. laspy with lazrs, scipy and numpy are needed; a folder of them can be named in NCLT_PY.

THE SCANS NEED LAYING. The set's own poses are good to about 0.2 m across a window and wander in height by half a metre to a metre, here and there more. So each day's scans, one every 1.2 m, are laid on one
another by their flat pieces (all six numbers of every scan at once), with a loose hold on the aerial ground; the second day is laid on the first the same way; and one shift and one turn for both
is solved on the building walls, never on trees. SO THE GROUND LASER CANNOT CHECK THE AERIAL GROUND OVER MORE THAN SOME 30 M: that part was taken from it. Within a few metres it can.

NOT SEEN IS NOT EMPTY. Only cubes are asked about that 15 m of beam or more went through. A beam that found nothing is a witness too, if it pointed up: the set leaves such beams out, but each firing
has 32 lasers in a known order, so the missing ones are known, and their direction with them. Trees that stand on one side alone (planted, felled, in the 4 years between) are found and left out.

WHAT THIS LASER CANNOT SAY. It gives one echo a pulse. The same crown cubes stop as many of its beams at 10-20 m as nearer, but a third fewer at 20-35 m: far twigs are lost. So light is asked within
17 m only, and the strength of crowns above 8 m is not asked. Where its ground lies 0.2 to 2 m over the flight's, both days alike, a few of its points (2 to 6 in 100) still land on the flight's ground: something stood there,
most likely dense low plants (a GUESS, no photo looked at; whether the flight missed them or they went before 2017 is not known).

THE CROWN'S EDGE, READ WITH CARE. Even the flight's OWN returns, one laser against itself, put the edge 0.9 to 2.6 m further in at 3 returns a square metre than at 100 (Philadelphia's drone thinned). So "the flight's own
returns end at the ground laser's edge" says nothing at 3 returns a square metre, and the edge in metres cannot judge a rule. The pulses summed over all squares of a zone can (own_pulses): they need no lending.
"""
import json, os, struct, subprocess, sys
if os.environ.get('NCLT_PY'):
    sys.path[:0] = os.environ['NCLT_PY'].split(':')
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

DAYS = ('2012-12-01', '2012-11-17')
# east and north of the set's origin (m): west, south, east, north; then where the set's frame stands on the aerial, to start from: east, north (m), turn (degrees)
WINDOWS = dict(A=((-740, -320, -640, -220), (-.2, -1.55, -.15)),   # a grove of big bare trees by a building
               B=((-300, -50, -200, 50), (.67, -1.6, -.3)),        # a road in a dip, banks, evergreens and bare trees
               D=((-175, -35, -75, 65), (1.35, -1.45, .05)))       # KEPT FOR JUDGING: a lawn with trees between buildings
# A fourth, C (-540, -180, -440, -80), was driven and laid as well and set aside: its mounds and hollows were made after the robot passed (level ground by the laser on both days where the flight has
# 1 m of mound, the lawn round them agreeing within 5 cm), and most of its trees were planted then.
UP0 = 270.      # the set counts height down from here
EPT = 'https://s3-us-west-2.amazonaws.com/usgs-lidar-public/USGS_LPC_MI_31Co_Washtenaw_2016_LAS_2019'
RE, RP, LA, LO = 6378135., 6356750., np.radians(42.293227), np.radians(-83.709657)  # the set's paper, table 3
NS = (RE * RP) ** 2 / ((RE * np.cos(LA)) ** 2 + (RP * np.sin(LA)) ** 2) ** 1.5
EW = RE ** 2 / np.hypot(RE * np.cos(LA), RP * np.sin(LA)) * np.cos(LA)
LAT = 42.293
E8, E26 = np.ones((3, 3), int), np.ones((3, 3, 3), int)
STEP, REACH, NEAR = .125, 35., 17.  # m: a beam's samples; how far a beam is followed; how far the light is asked
SEEN = 15.      # m of beam through a cube of 1 m
OPEN, STOPS = .002, .004  # stops a metre: under the first nothing is there, over the second something is


def merc(e, n):
    la = np.arcsin(n / NS) + LA
    return 6378137. * (np.arcsin(e / EW) + LO), 6378137. * np.log(np.tan(np.pi / 4 + la / 2))


def unmerc(x, y):
    return np.sin(x / 6378137. - LO) * EW, np.sin(2 * np.arctan(np.exp(y / 6378137.)) - np.pi / 2 - LA) * NS


# --- the packets ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Each laser's height over the sensor's own level, in its own frame. The sensor hangs upside down, so -30.67 looks up.
TILT = np.zeros(32)
TILT[0::2], TILT[1::2] = np.radians(-30.67 + np.arange(16) * 4 / 3), np.radians(-9.33 + np.arange(16) * 4 / 3)
LAG = np.radians(.0045)   # the head turns this much between one laser of a firing and the next
MAGIC, HEAD, HIT = 0xad9cad9cad9cad9c, struct.Struct('<QIQ'), np.dtype([('x', '<u2'), ('y', '<u2'), ('z', '<u2'), ('i', 'u1'), ('l', 'u1')])


def packets(read, keep, chunk=1 << 24, each=None, lot=20000):
    """The packets of a stream whose time `keep` wants, as [(time, bytes)]; or handed to `each`, a lot at a time (a day of them is over 7 GB). A packet: its mark, the count of its points, its time, 4 bytes, the points."""
    buf, i, out = b'', 0, []
    while True:
        more = read(chunk)
        buf, i = buf[i:] + more, 0
        while i + 24 <= len(buf):
            mark, n, t = HEAD.unpack_from(buf, i)
            if mark != MAGIC:
                raise ValueError('the packets are out of step')
            if i + 24 + 8 * n > len(buf):
                break
            k = keep(t)
            if k:
                out.append((t, buf[i + 24:i + 24 + 8 * n]))
            if each and out and (k is None or len(out) == lot):
                each(out)
                out = []
            if k is None:
                return out
            i += 24 + 8 * n
        if not more:
            if each and out:
                each(out)
            return out


def firings(P):
    """A packet is 12 firings of 32 lasers, and a laser that heard nothing is left out of it. Which one is missing is told by the lasers' own order: the range of every laser, 0 where nothing came back."""
    R, A, T, lost = [], [], [], 0
    for a in range(0, len(P), 20000):
        Q = P[a:a + 20000]
        k = np.concatenate([np.frombuffer(b, HIT) for _, b in Q])
        pk = np.repeat(np.arange(len(Q)), [len(b) // 8 for _, b in Q])
        new = np.r_[True, (k['l'][1:] <= k['l'][:-1]) | (pk[1:] != pk[:-1])]
        f, fp = np.cumsum(new) - 1, pk[new]
        n = np.bincount(fp, minlength=len(Q))
        slot = np.arange(len(fp)) - np.r_[0, np.cumsum(n)][:-1][fp]
        good = n[fp] == 12  # a firing nothing at all came back from cannot be told from its neighbour: such packets (2 in 100) are left out
        lost += int((n != 12).sum())
        x, y, z = (k[c] * .005 - 100 for c in 'xyz')
        l, az = k['l'].astype(int), np.arctan2(y, x)
        off = (az - az[new][f] + np.pi) % (2 * np.pi) - np.pi
        az0 = az[new] + np.bincount(f, off + l * LAG) / np.bincount(f)
        at = np.cumsum(good) - 1
        r, h = np.zeros((good.sum(), 32), 'u2'), good[f]
        r[at[f[h]], l[h]] = np.round(np.sqrt(x * x + y * y + z * z)[h] * 200)
        R.append(r)
        A.append(az0[good])
        T.append(np.array([t for t, _ in Q], float)[fp[good]] - (11 - slot[good]) * 46.08)
    return dict(r=np.vstack(R), az=np.concatenate(A).astype('f4'), t=np.concatenate(T)), lost


def pull(work, day, stream):
    import tarfile
    G = np.loadtxt(f'{work}/groundtruth_{day}.csv', delimiter=',', skiprows=1)
    G = G[np.isfinite(G).all(1)]
    np.save(f'{work}/gt_{day}.npy', G)
    spans = {}
    for w, (b, _) in WINDOWS.items():
        m = (G[:, 2] > b[0] - 45) & (G[:, 2] < b[2] + 45) & (G[:, 1] > b[1] - 45) & (G[:, 1] < b[3] + 45)
        c = np.flatnonzero(np.diff(np.r_[0, m.view('i1'), 0]))
        spans[w] = np.c_[G[c[::2], 0], G[c[1::2] - 1, 0]]
    every = np.vstack(list(spans.values()))
    end = every[:, 1].max()
    keep = lambda t: None if t > end else bool(((every[:, 0] <= t) & (t <= every[:, 1])).any())
    got = {w: [] for w in spans}

    def each(P):
        when = np.array([t for t, _ in P])
        for w, s in spans.items():
            k = np.flatnonzero(((when[:, None] >= s[:, 0]) & (when[:, None] <= s[:, 1])).any(1))
            if len(k):
                got[w].append(firings([P[i] for i in k]) + (len(k),))
    for t in (tar := tarfile.open(fileobj=stream, mode='r|gz', bufsize=1 << 20)):
        if t.name.endswith('velodyne_hits.bin'):
            packets(tar.extractfile(t).read, keep, each=each)
            break
    for w, s in spans.items():
        G = got.pop(w)
        F = {c: np.concatenate([g[0][c] for g in G]) for c in ('r', 'az', 't')}
        np.savez(f'{work}/f_{w}_{day}.npz', **F)
        print(json.dumps(dict(window=w, day=day, seconds=round(float((s[:, 1] - s[:, 0]).sum() / 1e6)), firings=len(F['t']), packets_left_out=round(sum(g[1] for g in G) / max(1, sum(g[2] for g in G)), 3))), flush=True)


def turn(roll, pitch, yaw):
    return Rotation.from_euler('ZYX', np.stack(np.broadcast_arrays(yaw, pitch, roll), -1)).as_matrix()


MOUNT, SEAT = turn(*np.radians((.807, .166, -90.703))), np.array([.002, -.004, -.957])  # the laser on the robot (table 4)
ENU = np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]])  # the set's north, east, down


def poses(G, t):
    """The laser's turn and place at each time by the set's own path, east, north, up."""
    X = np.stack([np.interp(t, G[:, 0], np.unwrap(G[:, k]) if k > 3 else G[:, k]) for k in range(1, 7)], 1)
    R = ENU @ turn(X[:, 3], X[:, 4], X[:, 5])
    return R @ MOUNT, X[:, :3] @ ENU.T + R @ SEAT


def rays(az, l):
    a, e = az - l * LAG, TILT[l]
    return np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1)


def points(r, az, R, o, far):
    f, l = np.nonzero((r > 0) & (r < far * 200))
    return np.einsum('nij,nj->ni', R[f], rays(az[f].astype(float), l)) * (r[f, l] / 200.)[:, None] + o[f]


# --- the aerial flight ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def aerial(work):
    import concurrent.futures as cf, io, urllib.request, laspy
    get = lambda u: urllib.request.urlopen(u, timeout=60).read()
    B = json.loads(get(EPT + '/ept.json'))['bounds']
    H, pad = json.loads(get(EPT + '/ept-hierarchy/0-0-0-0.json')), 90
    for w, (b, _) in WINDOWS.items():
        x, y = merc(np.array([b[0] - pad, b[2] + pad]), np.array([b[1] - pad, b[3] + pad]))
        todo, keys = ['0-0-0-0'], []
        while todo:
            k = todo.pop()
            if H.get(k) == -1:
                H.update(json.loads(get(f'{EPT}/ept-hierarchy/{k}.json')))
            d, i, j, l = map(int, k.split('-'))
            s = (B[3] - B[0]) / 2 ** d
            if H.get(k, 0) <= 0 or B[0] + i * s > x[1] or B[0] + (i + 1) * s < x[0] or B[1] + j * s > y[1] or B[1] + (j + 1) * s < y[0]:
                continue
            keys.append(k)
            todo += [f'{d + 1}-{2 * i + p}-{2 * j + q}-{2 * l + v}' for p in (0, 1) for q in (0, 1) for v in (0, 1)]

        def one(k):
            p = laspy.read(io.BytesIO(get(f'{EPT}/ept-data/{k}.laz')))
            a = np.c_[p.x, p.y, p.z, p.classification, p.return_number, p.number_of_returns, p.intensity]
            return a[(a[:, 0] > x[0]) & (a[:, 0] < x[1]) & (a[:, 1] > y[0]) & (a[:, 1] < y[1])]
        with cf.ThreadPoolExecutor(8) as ex:
            P = np.vstack(list(ex.map(one, keys)))
        e, n = unmerc(P[:, 0], P[:, 1])
        np.save(f'{work}/air_{w}.npy', np.c_[e, n, P[:, 2:]])  # east, north, height, class, return, returns, brightness
        x, y = merc(np.array([b[0] - 10., b[2] + 10]), np.array([b[1] - 10., b[3] + 10]))
        json.dump(dict(box=[x[0], y[0], x[1], y[1]], lat=LAT), open(f'{work}/box_{w}.json', 'w'))
        P = P[(P[:, 0] > x[0] - 14) & (P[:, 0] < x[1] + 14) & (P[:, 1] > y[0] - 14) & (P[:, 1] < y[1] + 14)]
        np.c_[P[:, :3], P[:, 6], P[:, 4], P[:, 5], P[:, 3], np.ones(len(P))].astype('<f8').tofile(f'{work}/pts_{w}.f64')
        m = (e > b[0]) & (e < b[2]) & (n > b[1]) & (n < b[3])
        print(json.dumps(dict(window=w, returns_a_square_metre=round(float(m.sum()) / ((b[2] - b[0]) * (b[3] - b[1])), 1))), flush=True)


class Land:
    """The aerial ground (class 2) as half-metre squares with their slope: a plane through the eight nearest returns."""
    def __init__(s, air, b, pad=75, c=.5):
        g = air[air[:, 3] == 2][:, :3]
        s.x0, s.y0, s.c = b[0] - pad, b[1] - pad, c
        s.n = (int((b[3] - b[1] + 2 * pad) / c), int((b[2] - b[0] + 2 * pad) / c))
        yy, xx = np.mgrid[:s.n[0], :s.n[1]] * c + c / 2
        d, i = cKDTree(g[:, :2]).query(np.c_[xx.ravel() + s.x0, yy.ravel() + s.y0], k=8)
        X = g[i, :2] - np.c_[xx.ravel() + s.x0, yy.ravel() + s.y0][:, None]
        A, W, m = np.concatenate([np.ones(X.shape[:2] + (1,)), X], -1), (1 / (d + .4) ** 2)[..., None], g[i, 2].mean(1)
        q = np.linalg.solve(np.einsum('nki,nkj->nij', A * W, A) + np.diag([0, .02, .02]), np.einsum('nki,nk->ni', A * W, g[i, 2] - m[:, None])[..., None])[..., 0]
        q[:, 0] = np.where(d[:, -1] > 2.5, np.nan, q[:, 0] + m)
        s.q = q.reshape(s.n + (3,))

    def __call__(s, p):
        i, j = np.floor((p[:, 1] - s.y0) / s.c).astype(int), np.floor((p[:, 0] - s.x0) / s.c).astype(int)
        inside = (i >= 0) & (j >= 0) & (i < s.n[0]) & (j < s.n[1])
        i, j = np.clip(i, 0, s.n[0] - 1), np.clip(j, 0, s.n[1] - 1)
        q = s.q[i, j]
        z = q[:, 0] + (p[:, 0] - s.x0 - (j + .5) * s.c) * q[:, 1] + (p[:, 1] - s.y0 - (i + .5) * s.c) * q[:, 2]
        return np.where(inside, z, np.nan), q[:, 1:]


# --- laying the scans ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def sift(p, v):
    return p[np.unique(np.floor(p / v).astype('i8') @ np.array([1, 1 << 20, 1 << 40]), return_index=True)[1]]


def flats(p, k, thick, wide, far):
    """Which points lie on a flat piece, and how it faces."""
    T = cKDTree(p)
    d, i = T.query(p, k=k, distance_upper_bound=far)
    ok, i = np.isfinite(d).all(1), np.minimum(i, len(p) - 1)
    X = p[i] - p[i].mean(1)[:, None]
    L, V = np.linalg.eigh(np.einsum('nki,nkj->nij', X, X) / k)
    return V[:, :, 0], ok & (np.sqrt(np.maximum(L[:, 0], 0)) < thick) & (L[:, 1] > wide), T


def normal(J, r, W):
    return (J * W[:, None]).T @ J, (J * W[:, None]).T @ r


def lay_scans(S, land, frame, where, log=print):
    """Every scan's six numbers at once. S: [{t, o: the laser's place, p: points less o, n: how each faces}]. First each scan on the next ones; then passes made at other times as well, and a loose
    hold on the aerial ground (its slow wander; a fifteenth of the weight of a scan's hold on its neighbour)."""
    n, rng = len(S), np.random.default_rng(0)
    O, T = np.array([s['o'] for s in S]), np.array([s['t'] for s in S])
    for s in S:
        s['T'] = cKDTree(s['p'])
        level, upright = np.flatnonzero(abs(s['n'][:, 2]) > .7), np.flatnonzero(abs(s['n'][:, 2]) < .3)
        s['use'] = np.r_[rng.permutation(level)[:1500], rng.permutation(upright)[:1500]]
        s['low'] = rng.permutation(level[(s['p'][level, 2] < 0) & (np.hypot(*s['p'][level, :2].T) < 25)])[:800]
    R, M = np.tile(np.eye(3), (n, 1, 1)), O.copy()
    far, apart = np.hypot(*(O[:, None, :2] - O[None, :, :2]).transpose(2, 0, 1)), abs(T[:, None] - T[None]) > 25e6
    pairs = {(i, j) for i in range(n) for j in (i + 1, i + 2, i + 4, i + 7) if j < n and far[i, j] < 14}
    for i in range(n):
        c = [j for j in np.argsort(far[i]) if far[i, j] < 11 and apart[i, j]]
        pairs |= {(min(i, j), max(i, j)) for j in c[:3] + c[6:8]}
    RF, c0, sh = frame

    def pair(i, j, gate):
        a, b = S[i], S[j]
        p, na = a['p'][a['use']] @ R[i].T, a['n'][a['use']] @ R[i].T
        d, k = b['T'].query((p + M[i] - M[j]) @ R[j], distance_upper_bound=gate)
        h, k = np.isfinite(d), np.minimum(k, len(b['p']) - 1)
        nb = b['n'][k] @ R[j].T
        h &= abs((nb * na).sum(1)) > .9
        if h.sum() < 100:
            return None
        q, m = b['p'][k[h]] @ R[j].T, nb[h]
        r = ((p[h] + M[i] - q - M[j]) * m).sum(1)
        return normal(np.c_[np.cross(p[h], m), m, -np.cross(q, m), -m], r, 1 / (1 + (r / max(.02, gate / 8)) ** 2)) + (np.median(abs(r)),)

    def hold(i, gate):
        p = S[i]['p'][S[i]['low']] @ R[i].T
        q = (p + M[i] - c0) @ RF.T + c0 + sh
        z, g = land(q)
        r = q[:, 2] - z
        h = np.isfinite(r) & (abs(r) < gate)
        if h.sum() < 40:
            return None
        m = np.c_[-g[h], np.ones(h.sum())] @ RF
        return normal(np.c_[np.cross(p[h], m), m], r[h], .15 / (1 + (r[h] / .08) ** 2)) + (np.median(abs(r[h])),)

    from concurrent.futures import ThreadPoolExecutor
    prior = np.tile(100 * (.03 / np.array([.03, .03, .02, .3, .3, 1.5])) ** 2, n)  # the set's own path, held loosely: 1 to 2 degrees, 0.3 m, 1.5 m in height
    for gate, loops, hang in [(.6, 0, 3.)] * 2 + [(.3, 0, 2.)] * 2 + [(1., 1, 1.5)] * 4 + [(.5, 1, .8)] * 6 + [(.25, 1, .4)] * 8:
        A, b, left, gap = np.zeros((6 * n, 6 * n)), np.zeros(6 * n), [], []
        use = [x for x in pairs if loops or not apart[x]]
        with ThreadPoolExecutor(4) as ex:
            got = list(ex.map(lambda x: pair(*x, gate), use))
        for x, out, at in [(g, left, np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6]) for (i, j), g in zip(use, got)] + [(hold(i, hang), gap, np.arange(6 * i, 6 * i + 6)) for i in range(n)]:
            if x is not None:
                A[np.ix_(at, at)] += x[0]
                b[at] += x[1]
                out.append(x[2])
        now = np.c_[Rotation.from_matrix(R).as_rotvec(), M - O].ravel()
        A[np.diag_indices(6 * n)] += prior
        x = -np.linalg.solve(A, b + prior * now).reshape(n, 6)
        R, M = Rotation.from_rotvec(x[:, :3]).as_matrix() @ R, M + x[:, 3:]
    moved = M - O
    log(json.dumps(dict(where, scans=n, pairs=len(pairs), of_them_other_passes=int(sum(apart[x] for x in pairs)), scan_on_scan_m=round(float(np.median(left)), 3), scan_on_aerial_ground_m=round(float(np.median(gap)), 3) if gap else None,
                        moved_m_east_north_up=np.percentile(abs(moved - np.median(moved, 0)), 90, 0).round(2).tolist())), flush=True)
    return dict(t=T, R=R, M=moved)


def frame_of(w):
    b, s = WINDOWS[w]
    return turn(0., 0., np.radians(s[2])), np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 0]), np.array([s[0], s[1], UP0])


def laid(work, w, day, step, last='last'):
    """The firings of a day in the aerial's frame: range (m, 0 none), azimuth, time, turn, place."""
    Z, G, K = np.load(f'{work}/f_{w}_{day}.npz'), np.load(f'{work}/gt_{day}.npy'), np.load(f'{work}/laid_{w}_{day}.npz')
    t, k = Z['t'][::step], K['t']
    i = np.clip(np.searchsorted(k, t), 1, len(k) - 1)
    near = np.minimum(abs(t - k[i - 1]), abs(t - k[i])) < 2.5e6
    r, az, t, i = Z['r'][::step][near], Z['az'][::step][near], t[near], i[near]
    u = np.clip((t - k[i - 1]) / (k[i] - k[i - 1]), 0, 1)
    u = np.where(k[i] - k[i - 1] > 8e6, np.round(u), u)[:, None]
    q = Rotation.from_matrix(K['R']).as_rotvec()
    R, o = poses(G, t)
    R, o = Rotation.from_rotvec(q[i - 1] * (1 - u) + q[i] * u).as_matrix() @ R, o + K['M'][i - 1] * (1 - u) + K['M'][i] * u
    RF, c, sh = frame_of(w)
    R, o = RF @ R, (o - c) @ RF.T + c + sh
    if last:
        Rz, s = K[last][:3], K[last][3]
        R, o = Rz @ R, (o - c) @ Rz.T + c + s
    return r, az, t, R, o


def on_walls(p, air, land, b, pad=25, c=.25):
    """One shift and turn that brings the ground laser's walls to the edges of the aerial roofs. A wall stands some way outside the outermost roof return, all round alike (solved too): so walls facing
    both ways are needed, and that is said."""
    from scipy.optimize import least_squares
    p = sift(p, .2)
    n, ok, _ = flats(p, 22, .06, .02, .9)
    z = land(p)[0]
    ok &= (abs(n[:, 2]) < .17) & (p[:, 2] - z > 3)
    p, n = p[ok], n[ok][:, :2]
    a = air[(air[:, 5] == 1)]
    a = a[a[:, 2] - land(a)[0] > 2.5][:, :3]
    a = a[flats(a, 9, .08, 0, 2.2)[1]]
    z0, size = np.floor(p[:, 2].min()), int((b[2] - b[0] + 2 * pad) / c)
    yy, xx = np.mgrid[:size, :size] * c + c / 2
    lvl, F = np.floor(p[:, 2] - z0).astype(int), {}
    for l in np.unique(lvl):  # at each metre of height, how far outside (+) or inside (-) a roof higher than it
        q = a[a[:, 2] > z0 + l + .3]
        if len(q) > 200:
            m = nd.distance_transform_edt(cKDTree(q[:, :2]).query(np.c_[xx.ravel() + b[0] - pad, yy.ravel() + b[1] - pad])[0].reshape(size, size) < .6) * c > .6
            F[l] = (nd.distance_transform_edt(~m) - nd.distance_transform_edt(m)) * c
    k = np.isin(lvl, list(F))
    p, n, lvl = p[k], n[k], lvl[k]
    mid = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])

    def out(v, p, lvl):
        q = p[:, :2] - mid
        q = np.c_[q[:, 0] - v[2] * q[:, 1], q[:, 1] + v[2] * q[:, 0]] + mid + v[:2]
        s = np.empty(len(p))
        for l in np.unique(lvl):
            m = lvl == l
            s[m] = nd.map_coordinates(F[l], [(q[m, 1] - b[1] + pad) / c - .5, (q[m, 0] - b[0] + pad) / c - .5], order=1, mode='nearest')
        return s
    k = abs(out(np.zeros(3), p, lvl)) < 1.6
    p, n, lvl = p[k], n[k], lvl[k]
    if len(p) < 500:
        return None
    soft = lambda s: np.sign(s) * np.sqrt(np.log1p((s / .25) ** 2))
    away = np.sign(out(np.zeros(3), np.c_[p[:, :2] + n * .7, p[:, 2]], lvl) - out(np.zeros(3), p, lvl))[:, None] * n
    side = np.round(np.degrees(np.arctan2(away[:, 1], away[:, 0])) / 90).astype(int) % 4
    each = np.bincount(side, minlength=4)
    even = np.sqrt(np.minimum(each.max() / np.maximum(each, 1), 5))[side]  # the four facings weigh alike, as far as five times
    fun = lambda v: np.r_[even * soft(out(v, p, lvl) - v[3]), np.sqrt((even ** 2).sum() * .02) * np.array([v[2] / .005, (v[3] - .2) / .3])]
    best = min((least_squares(fun, [e, q, 0, .2], diff_step=1e-2, x_scale=[.1, .1, .002, .1]) for e in (-.6, 0, .6) for q in (-.6, 0, .6)), key=lambda r: r.cost).x
    face = np.sign(out(best, np.c_[p[:, :2] + n * .7, p[:, 2]], lvl) - out(best, p, lvl))[:, None] * n
    return best[:3], dict(wall_points=len(p), facing={k: int((face @ np.array(v) > .9).sum()) for k, v in dict(east=(1, 0), north=(0, 1), west=(-1, 0), south=(0, -1)).items()}, wall_outside_the_roof_returns_m=round(float(best[3]), 2),
                          within_30_cm=round(float((abs(out(best, p, lvl) - best[3]) < .3).mean()), 2))


def low_squares(p, x0, y0, shape, c=.5, least=12, rough=.08):
    """The ground by a cloud from below: in each square the lowest steady layer (from its 20th lowest in a hundred: 12 cm under to 25 over), its mean; NaN where it is few or rough."""
    j, i = np.floor((p[:, 0] - x0) / c).astype(int), np.floor((p[:, 1] - y0) / c).astype(int)
    m = (i >= 0) & (j >= 0) & (i < shape[0]) & (j < shape[1])
    k, z, N = (i * shape[1] + j)[m], p[m, 2], shape[0] * shape[1]
    s = np.lexsort((z, k))
    k, z = k[s], z[s]
    u, a, n = np.unique(k, return_index=True, return_counts=True)
    g, lo = n >= least, np.full(N, np.nan)
    lo[u[g]] = z[a[g] + (n[g] * .05).astype(int)]
    h = z - lo[k]
    m = (h > -.12) & (h < .25)
    n = np.maximum(np.bincount(k[m], minlength=N), 1)
    v = np.bincount(k[m], h[m], N) / n
    sd = np.sqrt(np.maximum(np.bincount(k[m], h[m] ** 2, N) / n - v ** 2, 0))
    return np.where((n >= least) & (sd < rough), v + lo, np.nan).reshape(shape)


def on_land(p, land, b):
    """The same by the lie of the land: the shift at which the ground laser's ground fits the slopes."""
    sh = (int((b[3] - b[1]) * 2), int((b[2] - b[0]) * 2))
    v = low_squares(p, b[0], b[1], sh, rough=.05)
    i, j = np.nonzero(np.isfinite(v))
    P, s = np.c_[b[0] + (j + .5) / 2, b[1] + (i + .5) / 2, v[i, j]], np.zeros(3)
    for it in range(14):
        z, g = land(P + s)
        e = P[:, 2] + s[2] - z
        h = np.isfinite(e) & (abs(e) < max(.12, .5 * .8 ** it))
        A, q = normal(np.c_[-g, np.ones(len(e))][h], e[h], 1 / (1 + (e[h] / .04) ** 2))
        s -= np.linalg.solve(A, q)
    return dict(east_north_m=s[:2].round(2).tolist(), squares=len(P), steeper_than_12_in_100=int((np.hypot(*g.T) > .12).sum()), left_p10_50_90_m=np.percentile(e[h], (10, 50, 90)).round(3).tolist())


def lay(work, w):
    b, _ = WINDOWS[w]
    air = np.load(f'{work}/air_{w}.npy')
    air = air[~np.isin(air[:, 3], (7, 18))]
    land = Land(air, b)
    for day in DAYS:
        Z, G = np.load(f'{work}/f_{w}_{day}.npz'), np.load(f'{work}/gt_{day}.npy')
        t, r, az, S = Z['t'], Z['r'], Z['az'], []
        o = poses(G, t[::200])[1]
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(o[:, :2], axis=0).T))]
        last, fresh = -9., np.r_[True, np.diff(t[::200]) > 1e6]
        for i in range(len(run)):
            if (run[i] - last < 1.2 and not fresh[i]) or not (b[0] - 25 < o[i, 0] < b[2] + 25 and b[1] - 25 < o[i, 1] < b[3] + 25):
                continue
            last = run[i]
            a = np.searchsorted(t, [t[i * 200] - 160e3, t[i * 200] + 160e3])
            R, O = poses(G, t[a[0]:a[1]:2])
            p = points(r[a[0]:a[1]:2], az[a[0]:a[1]:2], R, O, 32)
            if len(p) < 4000:
                continue
            p = sift(p, .15)
            n, ok, _ = flats(p, 14, .03, .004, 1.2)
            S.append(dict(t=t[i * 200], o=O[len(O) // 2], p=p[ok] - O[len(O) // 2], n=n[ok]))
        del Z, r
        K = lay_scans(S, land, frame_of(w), dict(window=w, day=day))
        np.savez(f'{work}/laid_{w}_{day}.npz', **K)
    # the two days joined by their own flat pieces, which is good to a few cm; then both together set on the walls. Each day set on them alone is said too: how far those differ is what a placing is worth
    C, (_, c, _) = [seen_by(work, w, day, None) for day in DAYS], frame_of(w)
    R, s, left = onto(C[0], C[1], c)
    print(json.dumps(dict(window=w, second_day_laid_on_the_first=left)))
    C.append(np.vstack([C[0], (C[1] - c) @ R.T + c + s]))
    got = []
    for n, p in zip(DAYS + ('both',), C):
        v, say = on_walls(p, air, land, b)
        m = land(p)[0] > p[:, 2] - .4
        got.append(v)
        print(' ', n, 'by the walls:', json.dumps(dict(east_north_m=v[:2].round(2).tolist(), turn_deg=round(float(np.degrees(v[2])), 2), **say)), 'by the lie of the land:', json.dumps(on_land(p[m], land, b)), flush=True)
    for i, day in enumerate(DAYS):
        lay = [np.vstack([turn(0., 0., v[2]), [v[0], v[1], 0]]) for v in (got[2], got[i])]
        if i:
            lay[0] = np.vstack([lay[0][:3] @ R, lay[0][:3] @ s + lay[0][3]])
        np.savez(f'{work}/laid_{w}_{day}.npz', **np.load(f'{work}/laid_{w}_{day}.npz'), last=lay[0], alone=lay[1])


def seen_by(work, w, day, last, pad=20):
    """A day's points over a window, one every 15 cm."""
    b = WINDOWS[w][0]
    r, az, _, R, o = laid(work, w, day, max(1, len(np.load(f'{work}/f_{w}_{day}.npz')['t']) // 300000) | 1, last)
    p = points(r, az, R, o, 35)
    return sift(p[(p[:, 0] > b[0] - pad) & (p[:, 0] < b[2] + pad) & (p[:, 1] > b[1] - pad) & (p[:, 1] < b[3] + pad)], .15)


def onto(A, B, c):
    """The turn about c and the shift that lay cloud B on cloud A by their flat pieces, and what is left between them."""
    (na, oa, T), (nb, ob, _) = (flats(p, 16, .04, .01, .8) for p in (A, B))
    P, n, rng = B[ob], nb[ob], np.random.default_rng(0)
    k = np.r_[rng.permutation(np.flatnonzero(abs(n[:, 2]) > .7))[:30000], rng.permutation(np.flatnonzero(abs(n[:, 2]) < .2))[:30000]]
    P, n = P[k], n[k]
    R, s = np.eye(3), np.zeros(3)
    for it in range(30):
        gate = max(.2, 1.5 * .8 ** it)
        q = (P - c) @ R.T + c + s
        d, i = T.query(q, distance_upper_bound=gate)
        h, i = np.isfinite(d), np.minimum(i, len(na) - 1)
        h &= oa[i] & (abs((na[i] * (n @ R.T)).sum(1)) > .9)
        m, e = na[i][h], ((q - A[i]) * na[i]).sum(1)[h]
        H, v = normal(np.c_[np.cross((q - c - s)[h], m), m], e, 1 / (1 + (e / max(.03, gate / 6)) ** 2))
        x = -np.linalg.solve(H + 1e-6 * np.eye(6), v)
        R, s = Rotation.from_rotvec(x[:3]).as_matrix() @ R, s + x[3:]
    u = abs(m[:, 2]) > .7
    return R, s, dict(moved_m=s.round(3).tolist(), turned_deg=np.degrees(Rotation.from_matrix(R).as_rotvec()).round(2).tolist(), left_level_p10_50_90_m=np.percentile(e[u], (10, 50, 90)).round(3).tolist(), left_upright_m=np.percentile(e[~u], (10, 50, 90)).round(3).tolist())


def two_days(work, w):
    for how in ('last', 'alone'):
        print(json.dumps(dict(window=w, second_day_off_the_first=dict(last='as laid', alone='had each been set on the walls alone')[how], **onto(*[seen_by(work, w, day, how) for day in DAYS], frame_of(w)[1])[2])), flush=True)


# --- our reading --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
"""A CHANGE THAT WAS TRIED AND REFUSED (2026-12-25), kept so that it is not thought of again. canopy.js lends a square with fewer than four pulses of its own all the pulses of the eight squares round it. In a thin flight that is nearly every square, so an open square
beside a crown, whose own pulses all reached the grass, is given its neighbours' branches: our cubes reach a metre further out, faintly. `ownground`: a square whose own pulses say ground, all of them, keeps
them; one with a branch of its own, or with no pulse at all (a hole in a roof), borrows as before.
WHY REFUSED: it keeps the luck that says light and borrows against the luck that says dark, so it reads too light. Where one laser is both the reading and the truth (Philadelphia's drone thinned to 3 a square metre) the site as
it stands gives the light by crowns right, 0.765 / 0.840 / 0.927 for 0.760 / 0.839 / 0.921, and `ownground` 0.804 / 0.860 / 0.937, worse square by square and by 5 m in all three windows. Here too: the flight's own pulses summed over
the first square outside a crown reach the ground 0.90 to 0.94; the site says 0.86 to 0.93, `ownground` 0.93 to 0.95, and at the crown's edge squares it is 3 to 9 points too light. It did better on single beams in B and D (by 0.003 and 0.005).
Pooling the two sorts of square apart, which keeps the total, was tried as well: right in sum, worse square by square. It does no harm to houses: no kind changes."""
OWNGROUND = ('shade/canopy.js', '    const usePool = own[k] < minPulses - 1e-4;\n', '    const usePool = own[k] < minPulses - 1e-4 && (own[k] < 0.9 || own[k] > floor[k] + 1e-4);\n')
RUN = """
const [tool, pts, box, out, name, edit] = process.argv.slice(1);
const { shadeWith, buildWith, write } = await import(tool);
const { readFileSync, existsSync } = await import('node:fs');
const f = (p, T) => { const b = readFileSync(p); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const from = new URL('../../public/', tool).pathname, green = existsSync(box + '.green.f32') ? f(box + '.green.f32', Float32Array) : null;
const { dir, done } = name === 'site' ? shadeWith([], from) : shadeWith([name], from, { [name]: { why: '', edits: [JSON.parse(edit)] } });
try { const fin = await buildWith(dir, f(pts, Float64Array), JSON.parse(readFileSync(box, 'utf8')), { green, flight: 'off' }); write(out, fin); console.log(JSON.stringify({ read: name, photo: !!green, counts: fin.meta.counts })); } finally { done(); }
"""


def build(work, w, name='site'):
    tool = 'file://' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lidar-public.mjs')
    subprocess.run(['node', '--input-type=module', '-e', RUN, tool, f'{work}/pts_{w}.f64', f'{work}/box_{w}.json', f'{work}/{name}_{w}', name, json.dumps(OWNGROUND)], check=True)


def ours(folder):
    """What lidar-public.mjs wrote, turned to run south to north, and the corner its squares are counted from."""
    M = json.load(open(folder + '/meta.json'))
    g, nz = M['grid'], M['layers']['nz']
    O = dict(z0=M['layers']['z0'], x0=g['x0'], y0=g['y1'] - g['h'] * g['cell'], cell=g['cell'])
    for k, t in M['arrays'].items():
        a = np.fromfile(f'{folder}/{k}.bin', dict(Float32Array='<f4', Uint8Array='u1', Int16Array='<i2', Uint16Array='<u2')[t])
        O[k] = (a.reshape(g['h'], g['w'], nz) if a.size == g['h'] * g['w'] * nz else a.reshape(g['h'], g['w']))[::-1]
    return O


def own_pulses(P, O, way='equal shares'):
    """Every square's own pulses, nothing lent: what reached the ground, and what each cube stopped. P: the rows lidar-public.mjs reads."""
    h, w, nz = O['mu'].shape
    x, y = (P[:, 0] - O['x0']) / O['cell'], (P[:, 1] - O['y0']) / O['cell']
    m = (x >= 0) & (y >= 0) & (x < w) & (y < h) & ~np.isin(P[:, 6], (7, 18))
    k, z, ret, n = y[m].astype(int) * w + x[m].astype(int), P[m, 2], P[m, 4], np.maximum(P[m, 5], 1)
    W = {'equal shares': 1 / n, 'first echoes': (ret == 1) * 1., 'last echoes': (ret >= n) * 1.}[way]
    low, l = z <= O['ground'].ravel()[k] + .5, np.clip(np.floor(z - O['z0']).astype(int), 0, nz - 1)
    return np.bincount(k[low], W[low], h * w).reshape(h, w), np.bincount(k[~low] * nz + l[~low], W[~low], h * w * nz).reshape(h, w, nz)


def by_echo(P, O, way):
    """canopy.js's own sum (equal shares) and the two others a bare crown's darkness could be read by: any touch stops the pulse, only the last echo does."""
    F, R = own_pulses(P, O, way)
    lend = F + R.sum(-1) < 4 - 1e-4
    R, F = np.where(lend[..., None], nd.convolve(R, np.ones((3, 3, 1)), mode='constant'), R), np.where(lend, nd.convolve(F, np.ones((3, 3)), mode='constant'), F)
    R[R < 1e-6] = 0
    return -np.log(np.maximum(.01, 1 - R / np.maximum(F[..., None] + np.cumsum(R, -1), 1e-9))) * (R > 0), lend


def zones(P, readings, T):
    """THE CROWN'S EDGE WITHOUT LENDING. Squares sorted by the ground laser's crowns alone, so the flight's luck picks none of them: what share of the flight's own pulses reached the ground over all of a zone, and what each reading
    says of light straight down there."""
    F, R = own_pulses(P, readings['site'])
    lk, out = nd.binary_erosion(T['looked'], E8, 2) & ~T['house'] & ~T['alone'], {}
    off, deep_in, all_ = nd.distance_transform_edt(~T['laser']), nd.distance_transform_edt(T['laser']), F + R.sum(-1)
    down = {n: np.exp(-(x['mu'] * (x['z0'] + np.arange(x['mu'].shape[2]) + .5 - x['ground'][..., None] > .5)).sum(-1)) for n, x in readings.items()}
    for n, m in {'in the crown': deep_in >= 2, 'its edge squares': (deep_in > 0) & (deep_in < 2), 'the first square out': (off > 0) & (off < 1.5), 'the second': (off >= 1.5) & (off < 2.5), '3 to 6 out': (off >= 2.5) & (off < 6)}.items():
        m = m & lk
        if all_[m].sum() > 0:
            out[n] = dict(squares=int(m.sum()), own_pulses_reach_the_ground=round(float(F[m].sum() / all_[m].sum()), 3), **{k: round(float(v[m].mean()), 3) for k, v in down.items()})
    return out


# --- what the ground laser saw -----------------------------------------------------------------------------------------------------------------------------------------------------------------
def deep(a, nz):
    o = np.zeros(a.shape[:2] + (nz,), 'f4')
    o[..., :a.shape[2]] = a[..., :nz]
    return o


def beams_of(work, w, O, n=90000):
    """Each day: every beam's start, its way (a unit long), how far it got (m, 0 nothing), when; in squares of our grid (a metre each) and metres of height; and its near ground points, more of them."""
    def to(p):
        x, y = merc(p[:, 0], p[:, 1])
        return np.c_[(x - O['x0']) / O['cell'], (y - O['y0']) / O['cell'], p[:, 2]]
    D = []
    for day in DAYS:
        N = len(np.load(f'{work}/f_{w}_{day}.npz')['t'])
        r, az, t, R, o = laid(work, w, day, max(1, N // n) | 1)
        alive = (r > 0).mean(0) > .02  # one laser of the 32 is dead: its silence says nothing
        f, l = np.nonzero(np.broadcast_to(alive, r.shape))
        a = o[f]
        e = to(a + np.einsum('nij,nj->ni', R[f], rays(az[f].astype(float), l)))
        a = to(a)
        d = dict(o=a, d=e - a, r=r[f, l] / 200., t=t[f])
        r, az, t, R, o = laid(work, w, day, max(1, N // 400000) | 1)
        r = np.where(R[:, 2, 2][:, None] * np.sin(TILT)[None] < .2, r, 0)
        d['low'] = to(points(r, az, R, o, 16))
        D.append(d)
    return D


def follow(o, d, end, shape, z0, chunk=150000):
    """Every beam's samples inside the grid, STEP apart, up to `end` (m): which beam, how far along, which cube of half a metre."""
    s = (np.arange(int(REACH / STEP)) + .5) * STEP
    for a in range(0, len(o), chunk):
        i, j = np.nonzero(s[None] < end[a:a + chunk, None])
        x = o[a:a + chunk][i] + d[a:a + chunk][i] * s[j, None]
        x[:, 2] -= z0
        q = (x >= 0).all(1) & (x[:, 0] < shape[1]) & (x[:, 1] < shape[0]) & (x[:, 2] < shape[2])
        yield i[q] + a, s[j[q]], np.floor(x[q] * 2).astype(int)


def look(O, D):
    """Metres of beam through every half-metre cube and beams stopped in it, by day and by how far the laser stood (under 10 m, 10 to 20, beyond)."""
    h, w, nz = O['mu'].shape
    nz += 4
    sh, C = (2 * h, 2 * w, 2 * nz), 8 * h * w * nz
    L, H = np.zeros((2, 3, C), 'f4'), np.zeros((2, 3, C), 'f4')
    for i, b in enumerate(D):
        end = np.where(b['r'] > 0, np.minimum(b['r'] - .1, REACH), np.where(b['d'][:, 2] > .035, REACH, 0))  # nothing came back and it pointed up: it went through. Level or down: not known
        for _, s, x in follow(b['o'], b['d'], end, (h, w, nz), O['z0']):
            c, a = np.ravel_multi_index((x[:, 1], x[:, 0], x[:, 2]), sh), np.digitize(s, (10, 20))
            for q in range(3):
                L[i, q] += np.bincount(c[a == q], minlength=C) * STEP
        g = (b['r'] > 0) & (b['r'] < REACH)
        p = b['o'][g] + b['d'][g] * b['r'][g, None] - [0, 0, O['z0']]
        q = (p >= 0).all(1) & (p[:, 0] < w) & (p[:, 1] < h) & (p[:, 2] < nz)
        x, a = np.floor(p[q] * 2).astype(int), np.digitize(b['r'][g][q], (10, 20))
        c = np.ravel_multi_index((x[:, 1], x[:, 0], x[:, 2]), sh)
        for v in range(3):
            H[i, v] += np.bincount(c[a == v], minlength=C)
    return L.reshape((2, 3) + sh), H.reshape((2, 3) + sh)


def both(O, L, H):
    """What stands where, by both, and what stands by one alone. Buildings with two squares round them are left out: this is about plants."""
    cube = lambda a: a.reshape(a.shape[:2] + (a.shape[2] // 2, 2, a.shape[3] // 2, 2, a.shape[4] // 2, 2)).sum((3, 5, 7))
    L1, H1 = cube(L), cube(H)
    nz, V = L1.shape[-1], dict(byrange=(L1.sum(0), H1.sum(0)), byday=(L1.sum(1), H1.sum(1)))
    l, h = L1.sum((0, 1)), H1.sum((0, 1))
    zc = O['z0'] + np.arange(nz) + .5 - O['ground'][..., None]
    f = h / np.maximum(l, 1)
    house, own = nd.binary_dilation(O['kind'] == 1, E8, 2), deep(O['returns'], nz)
    air, seen = ((own > 0) & (zc > 2.5)).any(-1) & ~house, ((h >= 2) & (f > STOPS) & (zc > 2.5)).any(-1) & ~house
    b = (zc > 2.5) & (zc < 11)
    looked = ((l >= SEEN) & b).sum(-1) >= .8 * b.sum(-1)
    shut = lambda m: nd.binary_closing(np.pad(m, 2), E8)[2:-2, 2:-2]
    A, B, alone, notes = shut(air), shut(seen), np.zeros(air.shape, bool), []
    for n, m, src in (('only in the aerial (planted, or grown)', A & ~nd.binary_dilation(B, E8), A), ('only by the ground laser (gone by 2017)', B & ~nd.binary_dilation(A, E8), B)):
        lab, c = nd.label(nd.binary_erosion(m & looked, E8), E8)
        for i in range(1, c + 1):
            if (lab == i).sum() >= 3:
                alone |= nd.binary_dilation(lab == i, E8, 4) & src | nd.binary_dilation(lab == i, E8, 2)
                notes.append(n)
    # trunks and posts: half-metre stacks from 0.8 to 2.8 m that stop beams, small across
    G = np.kron(O['ground'], np.ones((2, 2)))
    L2, H2 = L.sum((0, 1)), H.sum((0, 1))
    z2 = O['z0'] + (np.arange(2 * nz) + .5) / 2 - G[..., None]
    hit = (H2 >= 3) & (H2 > .3 * L2)
    lab, c = nd.label(np.sum([(hit & (z2 >= a) & (z2 < a + .5)).any(-1) for a in (.8, 1.3, 1.8, 2.3)], 0) >= 3, E8)
    yy, xx = np.mgrid[:lab.shape[0], :lab.shape[1]] / 2 + .25
    P = []
    for i in range(1, c + 1):
        y, x = np.nonzero(lab == i)
        if len(y) > 9 or np.ptp(x) > 2 or np.ptp(y) > 2:
            continue
        k = (H2[y, x] * ((z2[y, x] > .8) & (z2[y, x] < 2.8))).sum(-1)
        cy, cx = (y + .5) @ k / k.sum() / 2, (x + .5) @ k / k.sum() / 2
        if house[int(cy), int(cx)]:
            continue
        d = np.hypot(yy - cy, xx - cx)
        ring, up = (d > 1) & (d < 3), z2 > 2.8
        high = (z2[d < .8] * (H2[d < .8] >= 1)).max()
        crown = ((H2[ring] >= 1) & up[ring]).sum() / max(1, ((L2[ring] > .5) & up[ring] & (z2[ring] < 8)).sum())
        s = slice(max(0, int(cy) - 2), int(cy) + 3), slice(max(0, int(cx) - 2), int(cx) + 3)
        P.append((cx, cy, high, crown, np.nan_to_num(O['top'][s]).max()))
    return dict(V, l=l, h=h, f=f, zc=zc, own=own, house=house, air=A, laser=B, looked=looked, alone=alone, notes=notes, posts=np.array(P).reshape(-1, 5), see=l >= SEEN, empty=(l >= SEEN) & (h <= 1) & (f < OPEN), full=(l >= SEEN) & (h >= 2) & (f > STOPS))


def spread(v, q=(10, 50, 90)):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return np.percentile(v, q).round(2).tolist() if len(v) else None


part = lambda a, b: round(float((a & b).sum() / max(1, b.sum())), 3)


def ground(O, D, T):
    out, sh, G = {}, (2 * O['ground'].shape[0], 2 * O['ground'].shape[1]), O['ground']
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        R = [np.nanmean(low_squares(b['low'], 0, 0, sh).reshape(sh[0] // 2, 2, sh[1] // 2, 2).swapaxes(1, 2).reshape(sh[0] // 2, sh[1] // 2, 4), -1) for b in D]
        e = G - np.nanmean(R, 0)
    d = (R[1] - R[0])[np.isfinite(R[1] - R[0])]
    out['the two days apart, p5 50 95 m'] = dict(squares=len(d), off=spread(d, (5, 50, 95)), over_10cm=round(float((abs(d) > .1).mean()), 3)) if len(d) else None
    s, crown, ok = np.hypot(*np.gradient(nd.gaussian_filter(G, 1))), T['air'] | T['laser'], ~T['house'] & np.isfinite(e)
    clear = ok & ~nd.binary_dilation(crown, E8)
    for n, m in {'open, under 5 in 100': clear & (s < .05), 'open, 5 to 15': clear & (s >= .05) & (s < .15), 'open, steeper': clear & (s >= .15), 'under crowns': ok & crown, 'under crowns, 10 and steeper': ok & crown & (s >= .1)}.items():
        if m.any():
            out['ours less the laser\'s, ' + n] = dict(squares=int(m.sum()), off=spread(e[m], (5, 50, 95)), over_10cm=round(float((abs(e[m]) > .1).mean()), 3))
    lab, n = nd.label(ok & (e < -.15), E8)
    size = nd.sum(lab > 0, lab, range(1, n + 1)) if n else np.zeros(1)
    out['ours more than 15 cm lower'] = dict(squares=int(size.sum()), in_patches_of_6_and_more=round(float(size[size >= 6].sum() / max(1, size.sum())), 2), more_than_15_higher=int((ok & (e > .15)).sum()))
    return out


def crowns(mu, O, T):
    """One reading of the crowns against the laser's cubes."""
    zc, see, ok, f = T['zc'], T['see'], ~T['house'] & ~T['alone'], T['f']
    mu = mu * (zc > .5)
    have, near = mu > 0, nd.binary_dilation(T['full'], E26)
    by = nd.binary_dilation(T['air'] | T['laser'], E8) & ok
    q = (zc > 2.5) & (zc < 12) & by[..., None] & see
    out = {'crown cubes, 2.5 to 12 m': dict(seen=int(q.sum()), of_the_lasers_we_have=part(have, q & T['full']), of_ours_beams_went_through=part(T['empty'], q & have), nothing_in_the_cubes_round_it_either=part(~near, q & have),
                                            our_darkness_there=round(float(mu[q & T['empty']].sum() / max(1e-9, mu[q].sum())), 2)),
           'strength, ours over the laser\'s, by height': {f'{a} to {b} m': round(float(mu[m].sum() / max(1e-9, f[m].sum())), 2) for a, b in ((1.5, 2.5), (2.5, 5), (5, 8)) for m in [by[..., None] & see & (zc > a) & (zc <= b)]}}
    yy, xx = np.mgrid[:ok.shape[0], :ok.shape[1]] + .5

    def luck(at, m):
        """How often something of ours is found the same way 3 to 6 m beside: in the square, within one square. A crown full of our cubes finds every trunk."""
        a = (have & m).any(-1)
        b = nd.maximum_filter(a, 3)
        r = [ok & (abs(np.hypot(yy - p[1], xx - p[0]) - 4.5) < 1.5) for p in at]
        return [round(float(np.mean([v[q].mean() for q in r if q.any()] or [0])), 2) for v in (a, b)]
    # trunks
    tr = [p for p in T['posts'] if p[2] > 5 and p[3] > .15 and p[4] > 4 and ok[int(p[1]), int(p[0])]]
    stem, S = np.zeros(ok.shape, bool), []
    b = (zc > .8) & (zc < 2.4)
    for p in tr:
        y, x = int(p[1]), int(p[0])
        s = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2)
        stem[s] = True
        S.append(((have & b)[y, x].any(), ((T['own'] > 0) & b)[y, x].any(), (have & b)[s].any(), (mu * b)[s].sum(), (f * b * see)[s].sum()))
    if S:
        S = np.array(S, float)
        out['trunks that stand in both, .8 to 2.4 m up'] = dict(trunks=len(S), something_in_its_square=round(S[:, 0].mean(), 2), a_return_of_its_own=round(S[:, 1].mean(), 2), within_a_square=round(S[:, 2].mean(), 2), strength_ours_over_the_lasers=round(S[:, 3].sum() / S[:, 4].sum(), 2), the_same_two_by_chance=luck(tr, b))
    # the underside, and the space beneath
    c = T['air'] & T['laser'] & ok & ~stem & T['looked']
    under = lambda m: np.where(m & (zc > 1.5), zc, 99).min(-1)
    lo, hi = under(T['full']), under(have)
    k = c & (lo < 12) & (hi < 90)
    quarter = lambda a: nd.percentile_filter(a, 25, size=5)
    m = (zc > .5) & (zc < np.minimum(quarter(lo), 12)[..., None] - .6) & c[..., None] & see
    out['the crown\'s underside, ours less the laser\'s, m'] = dict(a_square=spread((hi - lo)[k]), the_low_quarter_within_2_m=spread((quarter(hi) - quarter(lo))[k & (quarter(hi) < 90) & (quarter(lo) < 90)]), squares=int(k.sum()))
    out['the space under crowns'] = dict(cubes=int(m.sum()), beams_went_through=part(T['empty'], m), of_those_we_fill=part(have, m & T['empty']))
    # the edge
    lk = nd.binary_erosion(T['looked'], E8, 2) & ok
    rim = (T['laser'] & ~nd.binary_erosion(T['laser'], E8) & lk).sum()
    foot = ((mu > .02) & (zc > 2.5)).any(-1)
    out['crown edge out beyond the laser\'s, m'] = dict(our_cubes=round(float(((foot & lk).sum() - (T['laser'] & lk).sum()) / max(1, rim)), 2), our_own_returns=round(float(((T['air'] & lk).sum() - (T['laser'] & lk).sum()) / max(1, rim)), 2))
    S = []
    for p in tr:
        if any(0 < np.hypot(q[0] - p[0], q[1] - p[1]) < 7 and q[2] > 5 for q in T['posts']):
            continue
        b = (zc > 3) & (zc < 9) & see & ((np.hypot(yy - p[1], xx - p[0]) < 6) & ok)[..., None]
        at = lambda v: np.array([(v * b * xx[..., None]).sum(), (v * b * yy[..., None]).sum()]) / max(1e-9, (v * b).sum())
        if b.sum() > 200 and (mu * b).sum() > 0 and (f * b).sum() > 0:
            S.append(at(mu) - at(f))
    if S:
        out['trees that stand alone, ours beside the laser\'s, east north m'] = dict(trees=len(S), mean=np.mean(S, 0).round(2).tolist(), spread=np.std(S, 0).round(2).tolist())
    # thin and low things
    po = [p for p in T['posts'] if p[2] > 2.2 and p[3] < .05]
    out['posts and lamp poles'] = dict(posts=len(po), something_within_a_square=int(sum((have & (zc > .8) & (zc < p[2]))[max(0, int(p[1]) - 1):int(p[1]) + 2, max(0, int(p[0]) - 1):int(p[0]) + 2].any() for p in po)), by_chance=luck(po, (zc > .8) & (zc < 2.4))[1])
    l, h = T['byday']
    q = (zc > .6) & (zc < 2.4) & ok[..., None] & see & (l > 5).all(0)
    there = T['full'] & nd.binary_dilation(h[0] >= 1, E26) & nd.binary_dilation(h[1] >= 1, E26)  # on both days: no cars, no people
    out['low things, .6 to 2.4 m'] = dict(cubes=int((q & there).sum()), we_have=part(have, q & there), a_return_of_its_own=part(T['own'] > 0, q & there), of_ours_beams_went_through=part(T['empty'], q & have), ours=int((q & have).sum()))
    ring = (O['kind'] == 0) & nd.binary_dilation(np.isin(O['kind'], (2, 3)), E8) & ~nd.binary_dilation(O['kind'] == 1, E8)
    q = have & ring[..., None] & see
    out['open squares beside a crown'] = dict(squares=int(ring.sum()), light_straight_down=round(float(np.exp(-mu.sum(-1))[ring].mean()), 3), dark_cubes=int(q.sum()), beams_went_through=part(T['empty'], q))
    return out


def light(D, T, O, R, far=NEAR, every=2):
    """BEAMS FROM BELOW THROUGH CROWNS THAT STAND IN BOTH, each followed to `far`, or to the first square not asked about (a building, a tree on one side alone). How many get there, and how many our cubes
    would let through on the very same lines. R: {name: cubes}."""
    ok, crown, zc = ~T['house'] & ~T['alone'], nd.binary_dilation(T['air'] | T['laser'], E8), T['zc']
    out = []
    for b in D:
        k = np.flatnonzero(b['d'][:, 2] > .05)[::every]
        o, d, r, t = b['o'][k], b['d'][k], b['r'][k], b['t'][k]
        N, sh = len(k), zc.shape
        end = np.full(N, far)
        for i, s, x in follow(o, d, end, sh, O['z0']):
            m = ~ok[x[:, 1] // 2, x[:, 0] // 2]
            np.minimum.at(end, i[m], s[m] - STEP / 2)
        tau, path = {n: np.zeros(N) for n in R}, np.zeros(N)
        for i, s, x in follow(o, d, end, sh, O['z0']):
            c = x[:, 1] // 2, x[:, 0] // 2, x[:, 2] // 2
            m = (zc[c] > 1.5) & (s > 2)  # nearer than 2 m the laser is blind
            i, c = i[m], tuple(a[m] for a in c)
            path += np.bincount(i, crown[c[:2]] & (zc[c] > 2.5), N) * STEP
            for n, mu in R.items():
                tau[n] += np.bincount(i, mu[c], N) * STEP
        p = o + d * r[:, None]
        c = np.floor(p - [0, 0, O['z0']]).astype(int)
        inside = (r > 2) & (r < end) & (c >= 0).all(1) & (c[:, 0] < sh[1]) & (c[:, 1] < sh[0]) & (c[:, 2] < sh[2])
        hit = np.zeros(N, bool)
        hit[inside] = zc[c[inside, 1], c[inside, 0], c[inside, 2]] > 1.5
        k = path > 1.5
        out.append(dict(hit=hit[k], none=r[k] == 0, up=np.degrees(np.arcsin(np.clip(d[k, 2], -1, 1))), sec=(t[k] // 1e6), **{n: np.exp(-v[k]) for n, v in tau.items()}))
    A = {n: np.concatenate([a[n] for a in out]) for n in out[0]}
    if not len(A['hit']):
        return {}
    go, res = ~A['hit'], {}
    res['the laser\'s beams that get through'] = dict(beams=len(go), both_days=round(float(go.mean()), 3), each_day=[round(float(1 - a['hit'].mean()), 3) for a in out], of_all_nothing_came_back=round(float(A['none'].mean()), 2))
    _, g = np.unique(A['sec'], return_inverse=True)
    n = np.bincount(g)
    k = n > 30
    mean = lambda v: (np.bincount(g, v) / n)[k]
    for name in R:
        p, q = A[name], np.quantile(A[name], (0, .1, .25, .5, 1))
        res[name] = dict(gets_through=round(float(p.mean()), 3), a_beam_squared_off=round(float(((p - go) ** 2).mean()), 4), a_second_of_beams_off=round(float(np.sqrt(((mean(p) - mean(go)) ** 2).mean())), 3),
                         rising={f'{a} to {b}': (round(float(p[m].mean()), 2), round(float(go[m].mean()), 2)) for a, b in ((3, 12), (12, 20), (20, 33)) for m in [(A['up'] > a) & (A['up'] <= b)] if m.any()},
                         where_we_say=[(round(float(p[m].mean()), 2), round(float(go[m].mean()), 2)) for a, b in zip(q, q[1:]) for m in [(p >= a) & (p <= b)]])
    return res


def compare(readings, D, P=None):
    """readings: {name: what a build made}, the site's own first."""
    O = readings['site']
    T = both(O, *look(O, D))
    nz = T['zc'].shape[2]
    out = {'trees on one side alone, left out': T['notes'], 'ground': ground(O, D, T)}
    l, h = T['byrange']
    crown = ~T['house'][..., None] & (T['air'] | T['laser'])[..., None] & (T['zc'] > 3) & ~nd.binary_dilation(T['f'] > .3, E26)
    for a, b, n in ((0, 1, 'under 10 m and from 10 to 20'), (1, 2, '10 to 20 m and from beyond')):
        q = crown & (l[a] >= 10) & (l[b] >= 10)
        if q.any():
            out['the same crown cubes from ' + n + ': stops a metre'] = [round(float((h[i] / np.maximum(l[i], 1))[q].mean()), 4) for i in (a, b)] + [int(q.sum())]
    R = {n: deep(x['mu'], nz) * (T['zc'] > .5) for n, x in readings.items()}
    for n, mu in R.items():
        out[n] = crowns(mu, O, T)
        if n != 'site':
            gone = (R['site'] > 0) & (mu == 0) & T['see'] & ~T['alone'][..., None]
            out[n]['cubes it empties'] = dict(seen=int(gone.sum()), beams_all_went_through=part(T['h'] == 0, gone), kinds_that_change=int((readings[n]['kind'] != O['kind']).sum()))
        x = readings[n]
        z = O['z0'] + np.arange(x['mu'].shape[2]) + .5 - O['ground'][..., None]
        sky = lambda v: round(float(np.exp(-(v * (z > .5)).sum(-1))[O['kind'] != 1].mean()), 3)
        out[n]['light straight down on all but roofs'] = dict(bare=sky(x['mu']), **({'in leaf': sky(x['muOn'])} if 'muOn' in x else {}))
    if P is not None:
        for way in ('equal shares', 'first echoes', 'last echoes'):
            mu, lend = by_echo(P, O, way)
            R[way] = deep(mu, nz) * (T['zc'] > .5)
            if way == 'equal shares':
                out['light straight down by zones'] = zones(P, readings, T)
                m = np.isin(O['kind'], (2, 3)) & ~T['house']
                out['squares lent their neighbours\' pulses'] = dict(under_crowns=round(float(lend[m].mean()), 2), all=round(float(lend.mean()), 2))
    out['light along the beams, within %d m' % NEAR] = light(D, T, O, R)
    return out


# --- a made-up scene ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def made_up(seed=0):
    """40 by 40 m, level at 100 m, a bare crown that stops 1 beam in 5 a metre, with a trunk; a tree of ours that is not there; a laser that stands in 24 places. The beams stop by chance, as in a bare crown."""
    r = np.random.default_rng(seed)
    sh = (40, 40, 14)
    zz, yy, xx = 100 + np.arange(14) + .5, *np.mgrid[:40, :40] + .5
    crown = (np.hypot(xx - 20, yy - 20) < 5)[..., None] & (zz > 103) & (zz < 109)
    true = np.where(crown, .2, 0.)
    trunk = (20.5, 20.5, .25)
    D = []
    for day in range(2):
        a, n = np.linspace(0, 2 * np.pi, 24, endpoint=False) + day * .2, 60000
        i = r.integers(0, 24, n)
        o = np.c_[20 + (12 + 7 * (i % 2)) * np.cos(a[i]), 20 + (12 + 7 * (i % 2)) * np.sin(a[i]), np.full(n, 101.2)]
        az, el = 2 * np.pi * r.random(n), TILT[r.integers(0, 32, n)]
        d = np.c_[np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), -np.sin(el)]
        s = (np.arange(280) + .5) * STEP
        x = o[:, None] + d[:, None] * s[None, :, None]
        c = np.clip(np.floor(x - [0, 0, 100]).astype(int), 0, [39, 39, 13])
        inside = ((x[..., :2] >= 0) & (x[..., :2] < 40)).all(-1) & (x[..., 2] > 100) & (x[..., 2] < 114)
        mu = np.where(inside, true[c[..., 1], c[..., 0], c[..., 2]], 0)
        mu = np.where((np.hypot(x[..., 0] - trunk[0], x[..., 1] - trunk[1]) < trunk[2]) & (x[..., 2] < 104) & (x[..., 2] > 100), 99., mu)
        stop = np.cumsum(mu, 1) * STEP > r.exponential(size=(n, 1))
        t = np.where(stop.any(1), s[stop.argmax(1)], 0)
        floor = np.where(d[:, 2] < -.01, (100 - o[:, 2]) / np.minimum(d[:, 2], -.01), 1e9)
        t = np.where((t == 0) | (floor < t), np.where(floor < 60, floor, 0), t)
        D.append(dict(o=o, d=d, r=t, t=i * 1e6 + 1e9 * day, low=np.c_[40 * r.random((150000, 2)), 100 + r.normal(0, .01, 150000)]))
    kind, ret = np.where(crown.any(-1), 2, 0).astype('u1'), crown.astype('u1')
    O = dict(z0=100., mu=true.astype('f4'), ground=np.full((40, 40), 100., 'f4'), kind=kind, returns=ret, top=np.where(crown.any(-1), 9., 0.))
    return O, D, true


def scene(o, d):
    """How far a beam goes in a yard of a bumpy ground, a house and a bin: for the laying."""
    far = np.full(len(o), 99.)
    for lo, hi in (((8, 6, -1), (20, 14, 6)), ((-6, -9, -1), (-4, -7, 2.5)), ((-14, 10, -1), (-10, 18, 5))):
        with np.errstate(divide='ignore', invalid='ignore'):
            a, b = (np.array(lo) - o) / d, (np.array(hi) - o) / d
        n, f = np.fmax.reduce(np.fmin(a, b), 1), np.fmin.reduce(np.fmax(a, b), 1)
        far = np.where((n < f) & (n > 0), np.minimum(far, n), far)
    s = np.full(len(o), 0.)
    lie = lambda p: .6 * np.sin(p[:, 0] / 9) + .4 * np.cos(p[:, 1] / 7)
    for _ in range(60):  # onto the ground, step by step
        p = o + d * s[:, None]
        s += np.clip((p[:, 2] - lie(p)) / np.maximum(.15, -d[:, 2] + .15), -1, 2)
    p = o + d * s[:, None]
    s = np.where((abs(p[:, 2] - lie(p)) < .02) & (d[:, 2] < 0), s, 99)
    return np.minimum(far, s), lie


def selftest():
    ok = lambda c, w: c or sys.exit(f'lidar_nclt selftest: {w}')
    # packets there and back, a laser that heard nothing in its place
    r = np.random.default_rng(1)
    want, raw = np.where(r.random((36, 32)) < .7, r.uniform(3, 60, (36, 32)), 0), b''
    want[:, 0] = 9
    az = np.linspace(.1, .4, 36)
    for k in range(3):
        f, l = np.nonzero(want[12 * k:12 * k + 12])
        q = np.round((rays(az[12 * k + f], l) * want[12 * k + f, l][:, None] + 100) / .005).astype(int)
        h = np.zeros(len(f), HIT)
        h['x'], h['y'], h['z'], h['l'] = q[:, 0], q[:, 1], q[:, 2], l
        raw += HEAD.pack(MAGIC, len(f), 1000 * (k + 1)) + b'\0' * 4 + h.tobytes()
    import io
    F, lost = firings(packets(io.BytesIO(raw).read, lambda t: True, chunk=501))
    ok(lost == 0 and F['r'].shape == (36, 32) and abs(F['r'] / 200 - want).max() < .02 and abs(F['az'] - az).max() < .001, 'the packets came back otherwise')
    ok(len(packets(io.BytesIO(raw).read, lambda t: None if t > 2500 else t > 1500)) == 1, 'the times kept')
    lots = []
    ok(packets(io.BytesIO(raw).read, lambda t: None if t > 2500 else True, each=lots.extend, lot=1) == [] and len(lots) == 2, 'a lot at a time')
    e, n = unmerc(*merc(np.array([-700., 40]), np.array([-300., 90])))
    ok(np.allclose((e, n), ((-700, 40), (-300, 90)), atol=1e-6), 'the map and back')
    ok(np.allclose(rays(np.array([0.]), np.array([0]))[0] @ (ENU @ turn(0., 0., 0.) @ MOUNT).T, [-np.cos(TILT[0]), 0, -np.sin(TILT[0])], atol=.02), 'the laser hangs upside down and looks up')

    # laying: eighteen scans in a yard, each told a place that wanders by up to 40 cm in height
    S, true = [], []
    for k in range(18):
        o = np.array([-8 + k, 1.5 * np.sin(k / 3), 0])
        d = np.stack([np.cos(b := np.tile(np.linspace(0, 2 * np.pi, 700, endpoint=False), 32)) * (c := np.cos(np.repeat(TILT, 700))), np.sin(b) * c, -np.sin(np.repeat(TILT, 700))], -1)
        o[2] = scene(o[None], d[:1])[1](o[None])[0] + 1.2
        t = scene(np.tile(o, (len(d), 1)), d)[0]
        p = (o + d * t[:, None])[(t < 32) & (t > 2)] + r.normal(0, .01, ((t < 32) & (t > 2)).sum())[:, None] * .5
        p = sift(p, .15)
        nrm, flat, _ = flats(p, 14, .05, .004, 1.2)
        true.append(o)
        S.append(dict(t=k * 1e6, o=o + [0, 0, .4 * k / 17], p=p[flat] - o, n=nrm[flat]))
    x = r.uniform(-60, 60, (90000, 2))
    air = np.c_[x, scene(np.zeros((1, 3)), np.array([[0, 0, -1.]]))[1](x), np.full(len(x), 2.)]
    K = lay_scans(S, Land(air, (-20, -20, 20, 20), pad=30), (np.eye(3), np.zeros(3), np.zeros(3)), {}, log=lambda *a, **k: None)
    off = np.array([s['o'] for s in S]) + K['M'] - true
    ok(abs(off[:, 2]).max() < .04 and np.hypot(*(off - off.mean(0))[:, :2].T).max() < .08, f'the scans were laid {abs(off).max(0).round(3)} m out')

    # the compare: our map says just what is there; then a crown a metre too wide; then one twice too dark; then a tree where nothing stands; then one nobody looked at
    O, D, mu = made_up()
    P = compare(dict(site=O), D)
    q = P['light along the beams, within %d m' % NEAR]
    a, b = q["the laser's beams that get through"], q['site']
    ok(a['beams'] > 3000 and abs(a['both_days'] - b['gets_through']) < .02, f'the light: {a} {b}')
    ok(abs(P['ground']["ours less the laser's, open, under 5 in 100"]['off'][1]) < .02, 'the ground')
    c = P['site']
    ok(c['crown cubes, 2.5 to 12 m']['of_the_lasers_we_have'] > .97 and abs(c["crown edge out beyond the laser's, m"]['our_cubes']) < .15 and c['trunks that stand in both, .8 to 2.4 m up']['something_in_its_square'] == 0, json.dumps(c))
    wide = dict(O, mu=np.where(nd.binary_dilation(mu > 0, np.ones((3, 3, 1))), .2, 0).astype('f4'))
    P = compare(dict(site=O, wide=wide, dark=dict(O, mu=O['mu'] * 2)), D)
    q = P['light along the beams, within %d m' % NEAR]
    ok(P['wide']["crown edge out beyond the laser's, m"]['our_cubes'] > .7 and P['wide']['crown cubes, 2.5 to 12 m']['of_ours_beams_went_through'] > .2, json.dumps(P['wide']))
    ok(q['dark']['gets_through'] < q['site']['gets_through'] - .1 and q['dark']['a_beam_squared_off'] > q['site']['a_beam_squared_off'], 'twice too dark')
    new = {k: np.array(v) for k, v in O.items() if k != 'z0'} | dict(z0=O['z0'])
    s = slice(27, 34), slice(17, 24)
    new['mu'][s + (slice(3, 8),)], new['returns'][s + (slice(3, 8),)], new['kind'][s], new['top'][s] = .5, 1, 2, 8
    P = compare(dict(site=new), D)
    q = P['light along the beams, within %d m' % NEAR]
    ok(P['trees on one side alone, left out'] == ['only in the aerial (planted, or grown)'] and abs(q['site']['gets_through'] - q["the laser's beams that get through"]['both_days']) < .03, 'a tree planted since is not our fault')
    blind = [dict(b, **{k: b[k][m] for k in 'odrt'}) for b in D for m in [~((b['o'][:, 0] > 20) | (b['d'][:, 0] > 0))]]
    P = compare(dict(site=new), blind)
    ok(P['trees on one side alone, left out'] == [], 'what nobody looked at is not said to be empty')
    # our own sum: equal shares, and a square lent its neighbours' pulses
    G = dict(O, x0=0., y0=0., cell=1.)
    rows = [(10.5, 10.5, 100 + 5 * k, 0, 1, 1, 1) for k in (0, 1, 1, 0, 0)] + [(11.5, 10.5, 100, 0, 1, 1, 2)]
    m, lend = by_echo(np.array(rows, float), G, 'equal shares')
    F, R_ = own_pulses(np.array(rows, float), G)
    ok(F[10, 10] == 3 and R_[10, 10, 5] == 2 and F[10, 11] == 1 and R_[10, 11].sum() == 0, 'the pulses of its own')
    x = np.random.default_rng(3).random((20000, 2)) * 40  # a crown of 0.55 light, 12 pulses a square metre: summed, they give it back, and nothing outside
    c, up = np.hypot(x[:, 0] - 20, x[:, 1] - 20) < 5, np.random.default_rng(4).random(20000) < .45
    flight = np.c_[x, np.where(c & up, 106., 100.), np.zeros(20000), np.ones((20000, 2)), np.where(c & up, 1., 2.), np.ones(20000)]
    z = zones(flight, dict(site=G), both(G, *look(G, D)))
    ok(abs(z['in the crown']['own_pulses_reach_the_ground'] - .55) < .06 and z['the second']['own_pulses_reach_the_ground'] > .98, json.dumps(z))
    ok(abs(np.exp(-m[10, 10, 5]) - .6) < 1e-6 and not lend[10, 10] and lend[10, 11] and abs(np.exp(-m[10, 11, 5]) - 4 / 6) < 1e-6, 'our own sum')
    print('lidar_nclt selftest: ok. The made-up crown lets', a['both_days'], 'of the beams through, by our cubes', b['gets_through'])


def main(a):
    if a[:1] in (['selftest'], ['--selftest']):
        return selftest()
    if a[:1] == ['pull'] and len(a) == 3:
        return pull(a[1], a[2], sys.stdin.buffer)
    if a[:1] == ['aerial'] and len(a) == 2:
        return aerial(a[1])
    if a[:1] == ['lay'] and len(a) == 3:
        return lay(a[1], a[2])
    if a[:1] == ['days'] and len(a) == 3:
        return two_days(a[1], a[2])
    if a[:1] == ['build'] and len(a) in (3, 4):
        return build(*a[1:])
    if a[:1] == ['compare'] and len(a) == 3:
        R = {n: ours(f'{a[1]}/{n}_{a[2]}') for n in ('site', 'ownground') if os.path.exists(f'{a[1]}/{n}_{a[2]}/meta.json')}
        for k, v in compare(R, beams_of(a[1], a[2], R['site']), np.fromfile(f'{a[1]}/pts_{a[2]}.f64', '<f8').reshape(-1, 8)).items():
            print('==' if k in R else '  ', k, *([] if k in R or isinstance(v, dict) else [json.dumps(v)]))
            for n, x in (v.items() if isinstance(v, dict) else ()):
                print('     ', n + ':' if isinstance(x, (dict, list)) else n, json.dumps(x))
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
