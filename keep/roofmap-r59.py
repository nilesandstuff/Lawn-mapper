import sys; sys.path.insert(0, "/home/user/Lawn-mapper/scan/tools")
import numpy as np, edges as ED
# a main roof from y = 0 up (inside), its eave at y = 0 and 3 m high, right where the lidar has it; outside it, for x > 5, a porch roof 2.4 m deep, 0.9 m lower
x0, n1, st = 0., 10., .5; T = np.full((40, 40), np.nan)
for r in range(40):
    for c in range(40):
        e, n = x0 + c * st, n1 - r * st
        if n >= 0: T[r, c] = 3 + n * .4
        elif e > 5 and n > -2.4: T[r, c] = 2.1 + n * .1
for name, xs in (("open eave", np.arange(1, 5, .3)), ("eave over a porch", np.arange(6, 15, .3))):
    F = dict(Q=np.c_[xs, np.zeros(len(xs))], N=np.tile([0., -1.], (len(xs), 1))); print(name, ED.beside_roof(F, np.ones(len(xs), bool), np.zeros(len(xs)), np.full(len(xs), 3.), (T, x0, n1, st, st)))
