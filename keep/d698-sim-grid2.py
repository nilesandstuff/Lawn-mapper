import sys, json, multiprocessing as mp, os
from run2 import scen
def f(a):
    try: return scen(a)
    except Exception as e: return dict(a=a, err=repr(e))
if __name__ == "__main__":
    os.nice(10); jobs = json.load(open(sys.argv[1])); out = sys.argv[2]; have = {json.dumps(json.loads(l)["a"]) for l in open(out)} if os.path.exists(out) else set(); jobs = [j for j in jobs if json.dumps(j) not in have]
    with mp.get_context("fork").Pool(4) as p, open(out, "a") as h:
        for r in p.imap_unordered(f, jobs, chunksize=1): h.write(json.dumps(r, default=lambda x: x.item()) + "\n"); h.flush()
