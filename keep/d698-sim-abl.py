import pickle, sys, inspect, types
import finder as f0
src = open("finder.py").read()
def mod(name, *rep):
    s = src
    for a, b in rep: assert a in s, a; s = s.replace(a, b)
    m = types.ModuleType(name); sys.modules[name] = m; open(f"_{name}.py", "w").write(s); exec(compile(s, f"_{name}.py", "exec"), m.__dict__); return m
V = dict(as_is=f0, chance_by_count_only=mod("flat", ("s.off = np.bincount", "s.tab[:] = ((t[..., 0].sum((1, 2)) + 20 * m0) / (t[..., 1].sum((1, 2)) + 20))[:, None, None]; e = y - s.tab[c[:, 0], 0, 0]; s.off = np.bincount")), no_silence=mod("nosil", ("elif not cov:", "else:")), one_spell_enough=mod("one", ('f.get("two", 9) >= two', 'f.get("two", 9) >= 0')))
w = pickle.load(open("brushy101.pkl", "rb"))
for rec in (.5, .35):
    for nm, m in V.items():
        T = m.truth(w); P, _ = m.draw(w, rec, .2, "stick", 3, 1); C = m.np.array([p["c"][:2] for L in P for p in L]); F = m.told(m.B(m.spells(P), 3).seek(), C); n = {h: [m.told(m.B(m.spells([m.TV.null(p, h, m.np.random.default_rng((7, k, i))) for i, p in enumerate(P)]), 3).seek(), C)] for k, h in enumerate(m.NULLS)}; t = m.bar_of(F, n)
        print(rec, nm, "bar", t, list(m.mark([f for f in F if t and f["score"] >= t], T).values()), "at 25", list(m.mark([f for f in F if f["score"] >= 25], T).values()), [sum(f["score"] >= 25 for f in n[h][0]) for h in n], flush=True)
