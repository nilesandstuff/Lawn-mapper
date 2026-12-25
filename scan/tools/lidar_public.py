"""
OUR READING OF AN AERIAL FLIGHT HELD AGAINST A CLOUD THIRTY TIMES AS DENSE (core session, 2026-12-25; docs/TWIN-TUNING.md 6.63). The owner: "I really just want you to tune the AR, and lidar in
leaf off." Philadelphia has both, bare and three weeks apart: the city's flight of April 2025 and a drone of March 2025 (USGS, public domain, 88 to 122 points a square metre). The city's cloud is
thinned to what a yard here gets (2 to 5 points a square metre), the shade map's own code reads it (scan/tools/lidar-public.mjs build), and this says where that reading and the drone's part.

  python -I lidar_public.py thin <window.npz> <points a square metre> <seed> <out.f64>    whole pulses kept, plant classes taken away (most surveys name only the ground)
  python -I lidar_public.py compare <window.npz> <folder build wrote> [another ...]
  python -I lidar_public.py selftest

window.npz: `drone` (x, y, z, class, return, returns, brightness, scan angle, time) and `city` (x, y, z, class, return, returns, brightness, flags, time, flight line), metres from the window's
south-west corner on a north-up Mercator grid, and `info` (json: x0, y0 in EPSG:3857, lat, w, h in metres).

WHAT COUNTS. Only squares the drone LOOKED at are asked about; the rest are counted apart as not seen, never as false. Air is empty only where eight pulses or more went through that cube. A thing
that stood on one of the two days alone (a car) is left out by the city's own whole cloud. Hard and plant are told apart by the points: a hard top's fourteen nearest lie on a plane to 3.5 cm.

WHAT THE DRONE CANNOT SAY. Its laser is weaker and its beam narrower: thin twigs and dry stalks the aeroplane sees it misses (in one field 16% of the squares we call tree are bare to it). So its light
through a crown leans bright, and how much light a crown passes is given as three numbers: by its first echoes alone (any touch stops the pulse), by equal shares, by its last echoes alone.

IT IS THE LASER, NOT OUR READING AND NOT THE LEAVES (measured 2026-12-25, a second reading). The drone's OWN points thinned to 3 a square metre and read by the same code give the drone's own light
back: 0.80 for 0.80 (north), 0.73 for 0.72 (woods), 0.78 for 0.76 (south), where the city's give 0.65, 0.63 and 0.75. And the share of pulses that reach the ground AT ALL is the same for both
flights, drone / city 0.88 / 0.88, 0.81 / 0.84, 0.92 / 0.91, so nothing grew in the three weeks between. Only the first echo differs (stopped by nothing 0.73 / 0.44, 0.65 / 0.45, 0.61 / 0.59): the
city's laser reports a twig it half hits, and by equal shares each such report darkens the crown. So how dark a crown reads goes by the instrument as well as by the crown. Of our crown cubes the
drone "finds empty" (43 to 52%), 27 to 37% are said of the drone's own thinned points as well: that part is our spreading over neighbours, and the rest is the two flights.
"""
import json, sys
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

EIGHT = np.ones((3, 3), int)
KINDS = ('nothing', 'building', 'tree', 'solid tree', 'structure', 'unknown')
FINE = 0.5       # m, the drone's own squares; ours are 1 m
PLANE_M = 0.035  # a hard top's points lie on their plane to this
SEEN = 4         # drone returns a half-metre square


def thin(city, per, area, seed=1):
    """`per` returns a square metre, by whole pulses: a pulse is what shares a time and a flight line."""
    _, p = np.unique(np.c_[city[:, 8], city[:, 9]], axis=0, return_inverse=True)
    p = p.ravel()
    return city[(np.random.default_rng(seed).random(p.max() + 1) < per * area / len(city))[p]]


def to_f64(c, info):
    """The rows lidar-public.mjs reads. Classes 3 to 6 become 1: most surveys name only the ground."""
    k = np.cos(np.radians(info['lat']))
    return np.c_[info['x0'] + c[:, 0] / k, info['y0'] + c[:, 1] / k, c[:, 2], c[:, 6], c[:, 4], c[:, 5], np.where(np.isin(c[:, 3], (3, 4, 5, 6)), 1, c[:, 3]), np.ones(len(c))].astype('<f8')


def shape(P, k=14, far=0.6):
    """For every point: how far its neighbours lie off their plane (m), how flat they are (0 to 1), how level the plane is."""
    t = cKDTree(P[:, :3])
    R, F, U = np.full(len(P), np.nan, 'f4'), np.zeros(len(P), 'f4'), np.zeros(len(P), 'f4')
    for a in range(0, len(P), 400000):
        b = slice(a, a + 400000)
        d, i = t.query(P[b, :3], k=k)
        i = np.minimum(i, len(P) - 1)
        X = P[i, :3] - P[i, :3].mean(1)[:, None]
        L, V = np.linalg.eigh(np.einsum('nki,nkj->nij', X, X) / k)
        r = np.sqrt(np.maximum(L[:, 0], 0))
        r[d[:, -1] > far] = np.nan
        R[b], F[b], U[b] = r, (L[:, 1] - L[:, 0]) / np.maximum(L[:, 2], 1e-9), abs(V[:, 2, 0])
    return R, F, U


def squares(P, r, nx, ny):
    return np.minimum((P[:, 1] / r).astype(int), ny - 1) * nx + np.minimum((P[:, 0] / r).astype(int), nx - 1)


def coarse(m):
    """A half-metre raster as the share of each of our 1 m columns."""
    ny, nx = m.shape
    return m.reshape(ny // 2, 2, nx // 2, 2).swapaxes(1, 2).reshape(ny // 2, nx // 2, 4).mean(-1)


fine = lambda a: np.kron(a, np.ones((2, 2), a.dtype))


def truth(drone, city, info):
    """What stands where, by the drone. Rows run south to north."""
    nx, ny = int(round(info['w'] / FINE)), int(round(info['h'] / FINE))
    X, Y, N = nx // 2, ny // 2, nx * ny
    city = city[~np.isin(city[:, 3], (7, 18))]
    g = city[city[:, 3] == 2]
    t = cKDTree(g[:, :2])
    over = lambda P: P[:, 2] - np.median(g[np.minimum(t.query(P[:, :2], k=5)[1], len(g) - 1), 2], 1)
    h, hc = over(drone), over(city)
    k, k1, c1 = squares(drone, FINE, nx, ny), squares(drone, 1, X, Y), squares(city, 1, X, Y)
    up = h > 0.4
    hard = np.zeros(len(h), bool)
    if up.sum() > 14:
        R, F, U = shape(drone[up])
        hard[np.flatnonzero(up)] = (R < PLANE_M) & (F > 0.25) & (U > 0.5)
    count = lambda kk, m, n: np.bincount(kk[m], minlength=n)
    highest = lambda kk, v, n, none: (lambda a: (np.maximum.at(a, kk, v), a)[1])(np.full(n, none, float))
    nh = count(k, up, N)
    top = highest(k[hard], h[hard], N, -1.).reshape(ny, nx)
    is_hard = ((nh >= SEEN) & (count(k, hard, N) >= 0.5 * nh)).reshape(ny, nx)
    tall = nd.binary_closing(is_hard & (top > 2), np.ones((2, 2))) & (top > 2)
    a, n = nd.label(tall, EIGHT)
    b, _ = nd.label(is_hard & (top <= 2) & (top > 0.9), EIGHT)
    lab = np.where(a > 0, a, np.where(b > 0, b + n, 0))
    area = np.bincount(lab.ravel()) * FINE ** 2
    roof = (lab > 0) & (lab <= n) & (area[lab] >= 6)
    low = (lab > n) & (area[lab] >= 1.5)
    seen = (count(k, slice(None), N) >= SEEN).reshape(ny, nx)
    plant = (count(k, (h > 2) & ~hard, N) >= 2).reshape(ny, nx) & ~nd.binary_dilation(roof, EIGHT)
    bare = seen & (count(k, h > 0.5, N) == 0).reshape(ny, nx)
    near = abs(h) < 0.3
    ng = count(k1, near, X * Y)
    ground = np.where(ng >= 8, np.bincount(k1[near], drone[near, 2], X * Y) / np.maximum(ng, 1), np.nan).reshape(Y, X)
    return dict(drone=drone, h=h, k1=k1, X=X, Y=Y, lab=lab, area=area, top=top, roof=roof, low=low, seen=seen, plant=plant, bare=bare, ground=ground,
                top1=highest(k1, h, X * Y, -9.).reshape(Y, X), city_top=highest(c1, hc, X * Y, -9.).reshape(Y, X))


def ours(folder):
    """What lidar-public.mjs build wrote, turned to run south to north."""
    M = json.load(open(folder + '/meta.json'))
    h, w, nz = M['grid']['h'], M['grid']['w'], M['layers']['nz']
    A = {'z0': M['layers']['z0']}
    for k, t in M['arrays'].items():
        a = np.fromfile(f'{folder}/{k}.bin', dict(Float32Array='<f4', Uint8Array='u1', Int16Array='<i2', Uint16Array='<u2')[t])
        A[k] = (a.reshape(h, w, nz) if a.size == h * w * nz and nz > 1 else a.reshape(h, w))[::-1]
    return A


def spread(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return [round(float(x), 2) for x in np.percentile(v, (10, 50, 90))] if len(v) else None


def shares(kind, m):
    return dict(squares=int(m.sum()), **({n: round(float((kind[m] == i).mean()), 3) for i, n in enumerate(KINDS)} if m.any() else {}))


def light(mu, z0, ground, floor=0.5):
    zc = z0 + np.arange(mu.shape[2]) + 0.5 - ground[..., None]
    return np.exp(-(mu * (zc > floor)).sum(-1))


def compare(T, O):
    kind, X, Y, out = O['kind'], T['X'], T['Y'], {}
    roof, plant, bare, low = (coarse(T[k]) for k in ('roof', 'plant', 'bare', 'low'))
    looked = coarse(T['seen']) >= 0.75
    out['not seen by the drone, of all squares'] = round(float(1 - looked.mean()), 3)
    # the ground
    e, near = O['ground'] - T['ground'], nd.binary_dilation(roof > 0, EIGHT, 2)
    for n, m in {'open': looked & ~near & (plant == 0), 'under crowns': looked & ~near & (plant >= 0.5), 'by a house': looked & near & (roof == 0)}.items():
        v = e[m & np.isfinite(e)]
        out['ground, ' + n] = dict(squares=len(v), off_m=spread(v), over_10cm=round(float((abs(v) > 0.1).mean()), 3) if len(v) else None)
    # what we say of what stands there
    big = T['roof'] & (T['area'][T['lab']] >= 30)
    out['roofs of 30 m2 and more'] = shares(kind, looked & (coarse(big) >= 0.75))
    out['small roofs (6 to 30 m2)'] = shares(kind, looked & (coarse(T['roof'] & ~big) >= 0.5))
    out['low hard things (0.9 to 2 m)'] = shares(kind, looked & (low >= 0.5) & (T['city_top'] > 0.7))
    out['plant over 2 m'] = shares(kind, looked & (plant >= 0.75) & (T['city_top'] > 2))
    out['open ground'] = shares(kind, looked & (bare == 1) & (T['city_top'] < 0.5))
    # and the reverse: what stands where we say a kind
    hard = nd.binary_dilation((roof > 0) | (low > 0), EIGHT)
    for i, n in ((1, 'building'), (2, 'tree'), (3, 'solid tree'), (4, 'structure')):
        m = (kind == i) & looked
        out['where we say ' + n] = dict(squares=int(m.sum()), **({'something hard within a column': round(float(hard[m].mean()), 3), 'plant': round(float((plant[m] > 0).mean()), 3), 'nothing by the drone': round(float((bare[m] == 1).mean()), 3)} if m.any() else {}))
    # roofs: height, and how far the edge is out
    said = fine((kind == 1).astype('u1')) > 0
    m = T['roof'] & nd.binary_erosion(T['roof'], EIGHT) & said & (T['top'] > 1)
    out['roof height off, m'] = spread((fine(O['roof']) - T['top'])[m])
    edges, (lab, _) = [], nd.label(T['roof'], EIGHT)
    for i, s in enumerate(nd.find_objects(lab), 1):
        s = tuple(slice(max(a.start - 8, 0), a.stop + 8) for a in s)
        m = lab[s] == i
        if m.sum() * FINE ** 2 < 60:
            continue
        by = nd.binary_dilation(m, EIGHT, 5) & ~nd.binary_dilation((lab[s] > 0) & ~m, EIGHT, 3) & T['seen'][s]
        edges.append(float(((said[s] & ~m & by).sum() - (m & ~said[s]).sum()) * FINE ** 2 / ((m & ~nd.binary_erosion(m)).sum() * FINE)))
    out['roof edges out by, m (each roof of 60 m2 and more)'] = [round(x, 2) for x in edges]
    # crowns: cube by cube where eight pulses and more went through, and the light straight down
    mu, z0, D, h, k = O['mu'], O['z0'], T['drone'], T['h'], T['k1']
    nz = mu.shape[2]
    down, fl = abs(D[:, 7]) < 10, h <= 0.5
    at = k * nz + np.clip(np.floor(D[:, 2] - z0).astype(int), 0, nz - 1)
    c = np.bincount(at[~fl], minlength=X * Y * nz).reshape(Y, X, nz)
    came = np.bincount(k[fl & down], minlength=X * Y).reshape(Y, X, 1) + np.cumsum(np.bincount(at[~fl & down], minlength=X * Y * nz).reshape(Y, X, nz), -1)
    zc = z0 + np.arange(nz) + 0.5 - O['ground'][..., None]
    by = looked & nd.binary_dilation(plant > 0, EIGHT, 2) & (roof == 0) & ~nd.binary_dilation(roof > 0, EIGHT)
    asked, we, it = by[..., None] & (came >= 8) & (zc > 2) & (zc < 35), mu > 0, c > 0
    part = lambda a, b: round(float(a.sum() / max(1, b.sum())), 3)
    out['crown cubes'] = dict(asked=int(asked.sum()), of_the_drones_we_have=part(asked & it & we, asked & it), of_ours_it_finds_empty=part(asked & we & ~it, asked & we),
                              and_empty_all_round=part(asked & we & ~nd.binary_dilation(it, np.ones((3, 3, 3))), asked & we))
    way = {}
    for n, wt in (('any touch stops it', (D[:, 4] == 1) * 1.), ('equal shares', 1 / np.maximum(1, D[:, 5])), ('last echoes', (D[:, 4] == D[:, 5]) * 1.)):
        t = np.bincount(k[down], wt[down], X * Y).reshape(Y, X)
        way[n] = (np.bincount(k[down & fl], wt[down & fl], X * Y).reshape(Y, X) / np.maximum(t, 1e-9), t >= 5)
    good = by & np.all([v[1] for v in way.values()], 0)
    yy, xx = np.mgrid[:Y, :X]
    b = (yy // 5) * (X // 5 + 1) + xx // 5  # blocks of 5 m: a shaded patch, not a twig
    n = np.bincount(b[good], minlength=b.max() + 1)
    block = lambda a: np.bincount(b[good], a[good], b.max() + 1) / np.maximum(n, 1)
    keep = (n >= 13) & (block(plant) > 0.2)
    if keep.any():
        a = block(light(mu, z0, O['ground']))[keep]
        out['light straight down under crowns'] = dict(blocks=int(keep.sum()), ours=round(float(a.mean()), 3), **{n: round(float(block(v[0])[keep].mean()), 3) for n, v in way.items()},
                                                       a_block_off_by=round(float(abs(a - block(way['equal shares'][0])[keep]).mean()), 3))
    m = looked & (plant >= 0.75) & (O['top'] > 2) & (T['city_top'] > 2)
    wide = lambda a: nd.maximum_filter(np.nan_to_num(a, nan=-9), 5)
    out['crown top off, m'] = dict(a_column=spread((O['top'] - T['top1'])[m]), the_tallest_within_2_m=spread((wide(O['top']) - wide(T['top1']))[m]))
    return out


def made_up(seed=0):
    """A made-up yard: level ground at 10 m, a house, a shed, one bare crown, and a corner the drone never flew."""
    r = np.random.default_rng(seed)
    info = dict(x0=-9e6, y0=4.8e6, lat=40., w=40., h=40.)
    def cloud(n):
        x, y = r.random((2, n)) * 40
        z = np.full(n, 10.)
        z[(x > 5) & (x < 17) & (y > 5) & (y < 15)] = 16.
        z[(x > 25) & (x < 28) & (y > 5) & (y < 8)] = 12.4
        crown = (np.hypot(x - 28, y - 28) < 5) & (r.random(n) < 0.4)
        z[crown] = 14 + 4 * r.random(crown.sum())
        z += r.normal(0, 0.01, n)
        return x, y, z, (abs(z - 10) < 0.1)
    x, y, z, g = cloud(160000)
    away = (x < 10) & (y > 30)
    drone = np.c_[x, y, z, g, np.ones((len(x), 2)), np.full(len(x), 9.), np.zeros(len(x)), np.arange(len(x))][~away]
    x, y, z, g = cloud(32000)
    city = np.c_[x, y, z, np.where(g, 2, 1), np.ones((len(x), 2)), np.full(len(x), 9.), np.zeros(len(x)), np.arange(len(x)) // 2, np.zeros(len(x))]  # two returns a pulse, by its time
    yy, xx = np.mgrid[:40, :40] + 0.5
    kind = np.zeros((40, 40), 'u1')
    kind[(xx > 5) & (xx < 17) & (yy > 5) & (yy < 15)] = 1
    kind[(xx > 25) & (xx < 28) & (yy > 5) & (yy < 8)] = 4
    kind[np.hypot(xx - 28, yy - 28) < 5] = 2
    mu = np.zeros((40, 40, 10), 'f4')
    mu[kind == 1, :6] = 4.6
    mu[kind == 4, :3] = 4.6
    mu[kind == 2, 4:8] = -np.log(0.6) / 4
    O = dict(kind=kind, z0=10., mu=mu, ground=np.full((40, 40), 10., 'f4'), roof=np.where(kind == 1, 6., np.nan), top=np.select([kind == 1, kind == 4, kind == 2], [6., 2.4, 8.], 0.))
    return drone, city, info, O


def selftest():
    drone, city, info, O = made_up()
    c = thin(city, 3, 1600)
    assert abs(len(c) / 1600 - 3) < 0.2, len(c)
    assert (np.unique(c[:, 8], return_counts=True)[1] == 2).all(), 'a pulse was cut in two'
    f = to_f64(c, info)
    assert f.shape[1] == 8 and np.isclose((f[:, 0].max() - f[:, 0].min()) * np.cos(np.radians(40)), 40, atol=0.5)
    T = truth(drone, city, info)
    R = compare(T, O)
    assert R['roofs of 30 m2 and more']['building'] == 1, R
    assert R['small roofs (6 to 30 m2)']['structure'] == 1
    assert R['plant over 2 m']['tree'] > 0.98 and R['open ground']['nothing'] > 0.99
    assert abs(R['roof height off, m'][1]) < 0.05 and abs(R['roof edges out by, m (each roof of 60 m2 and more)'][0]) < 0.1
    L = R['light straight down under crowns']
    assert abs(L['ours'] - L['equal shares']) < 0.05, L
    # the corner the drone never flew: a house of ours there is not counted false, and is said
    P = {k: np.array(v) for k, v in O.items()}
    P['kind'][32:38, 2:8] = 1
    S = compare(truth(drone, city, info), P)
    assert S['where we say building'] == R['where we say building'] and S['not seen by the drone, of all squares'] > 0.05, S['where we say building']
    # a house of ours where the drone looked and nothing stands IS counted; so is a shed called a tree
    P['kind'][20:26, 5:11] = 1
    P['kind'][P['kind'] == 4] = 2
    S = compare(T, P)
    assert S['where we say building']['nothing by the drone'] > 0.2 and S['small roofs (6 to 30 m2)']['tree'] == 1
    # an edge a metre out all round
    P = dict(O, kind=np.where(nd.binary_dilation(O['kind'] == 1, EIGHT), 1, O['kind']))
    assert 0.8 < compare(T, P)['roof edges out by, m (each roof of 60 m2 and more)'][0] < 1.3
    print('lidar_public selftest: ok')


def main(a):
    if a[:1] == ['selftest'] or a[:1] == ['--selftest']:
        return selftest()
    if a[:1] == ['thin'] and len(a) == 5:
        Z = np.load(a[1])
        I = json.loads(str(Z['info']))
        c = thin(Z['city'], float(a[2]), I['w'] * I['h'], int(a[3]))
        to_f64(c, I).tofile(a[4])
        return print(json.dumps(dict(returns=len(c), a_square_metre=round(len(c) / (I['w'] * I['h']), 2))))
    if a[:1] == ['compare'] and len(a) > 2:
        Z = np.load(a[1])
        T = truth(Z['drone'], Z['city'], json.loads(str(Z['info'])))
        for f in a[2:]:
            print('==', f.rstrip('/').split('/')[-1])
            for k, v in compare(T, ours(f)).items():
                print('  ', k + ':', json.dumps(v))
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
