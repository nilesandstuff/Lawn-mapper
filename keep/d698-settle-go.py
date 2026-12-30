import multiprocessing as mp, json, sys, os
from run2 import *
def f(a):
    try: return scen(a)
    except Exception as e:
        import traceback; return dict(a=a,err=traceback.format_exc()[-600:])
if __name__=="__main__":
    os.nice(5); J=[["bare143",.35,.2,"stick",3,1],["bare143",.35,.6,"stick",3,1],["brushy141",.3,.2,"stick",3,1],["busy142",.3,.2,"stick",3,1],["dense145",.3,.2,"stick",3,1],["brushy141",.2,.2,"stick",3,1]]
    with mp.get_context("fork").Pool(4) as p, open("go.jsonl","w") as h:
        for r in p.imap_unordered(f,J,chunksize=1): r.pop("finds",0); h.write(json.dumps(r,default=lambda x:x.item())+"\n"); h.flush()
