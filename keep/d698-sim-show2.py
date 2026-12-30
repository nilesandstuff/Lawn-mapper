import sys, json
R=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
R.sort(key=lambda r:json.dumps(r["a"]))
for r in R:
    if "err" in r: print(r); continue
    L=[f for f in r["finds"] if r["bar"] and f[0]>=r["bar"]]
    # share test: photos with it / photos that hold it, against the middle of the finds
    import statistics as S
    out=""
    if L:
        m=S.median([f[1]/f[2] for f in L]); K=[f for f in L if f[1]/f[2]>=.6*m]; out=f"share≥.6mid: {len(K)} right {sum(f[4]<1 for f in K)}"; K=[f for f in L if f[3]>=5]; out+=f" thick≥5: {len(K)} right {sum(f[4]<1 for f in K)}"
    print(*r["a"], "| rec %.2f true %.1f stick %.2f rand %.2f"%tuple(r["st"].values()), "| bar1",r["bar1"],r["first"][:5],"| bar2",r["bar"],"n",r["n"],"6in",r["six"],"12in",r["twelve"],"thing",r["thing"],"none",r["none"],"got",r["got"],"/",r["can"],"|",out, "| J",r.get("places"),r.get("shown"),r.get("moved"),r.get("passed"),r.get("mpassed"),r.get("word"), r.get("bars"),r.get("shown_good"),"s",r["s"])
