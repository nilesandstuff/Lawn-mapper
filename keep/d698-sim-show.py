import sys, json
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
R.sort(key=lambda r:json.dumps(r["a"]))
for r in R:
    if "err" in r: print(r); continue
    print(*r["a"], "| real rec %.2f true %.1f stick %.2f rand %.2f"%tuple(r["st"].values()), "| bar",r["bar"],"finds",r["n"],"6in",r["six"],"12in",r["twelve"],"thing",r["thing"],"none",r["none"],"got",r["got"],"/",r["can"], "| at15:",r["score"]["15"],"25:",r["score"]["25"], "| J",r.get("places"),r.get("shown"),r.get("moved"),r.get("word"), r.get("bars"),"s",r["s"])
