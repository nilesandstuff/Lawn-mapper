import json,sys,numpy as np,glob,os,common as c
from marks import M
SZ=[(8,20),(20,60),(60,9999)]
def runs(b): j=np.flatnonzero(np.diff(np.r_[0,np.asarray(b).astype(int),0])).reshape(-1,2); return [tuple(map(int,q)) for q in j]
def dedupe(R):
    K=[]
    for r in sorted(R,key=lambda r:(r[3] if len(r)>3 else 0,-r[2])):
        for k in K:
            ov=min(r[1],k[1])-max(r[0],k[0]); 
            if ov>.6*min(r[1]-r[0],k[1]-k[0]): break
        else: K.append(r)
    return K
def ov(a,b): return max(0,min(a[1],b[1])-max(a[0],b[0]))
def score(get,rows,truth=None,minw=6,lst=None):
    "get(row)-> [(a,b)]; truth: Cana trunks, no other marks"
    F={s:[0,0] for s in SZ}; SE={s:0 for s in SZ}; E=[];Wd=[]; fp={}; tot=0; n=0; good=0; phot=set()
    for k in rows:
        m=M[k] if truth is None else dict(T=truth[k]); phot.add(k.rstrip('b')); D=[d for d in get(k) if d[1]-d[0]>=minw]; tot+=len(D)
        for t in m['T']:
            w=t[1]-t[0]
            if w<8: continue
            s=next(s for s in SZ if s[0]<=w<s[1]); F[s][1]+=1; best=None; mk=np.zeros(1300,bool)
            for d in D: mk[max(0,d[0]):d[1]]=1
            SE[s]+=mk[t[0]:t[1]].mean()>=.6
            for d in D:
                dm=(d[0]+d[1]-t[0]-t[1])/2; q=(d[1]-d[0])/w
                if abs(dm)<=max(3,.25*w) and .5<=q<=2 and (best is None or abs(dm)<abs(best[0])): best=(dm,d[0]-t[0],d[1]-t[1],w)
            if best: F[s][0]+=1; E.append(best)
        for d in D:
            w=d[1]-d[0]; tr=max([ov(d,(t[0]-4,t[1]+4)) for t in m['T']],default=0)
            if tr>=.3*w: good+=1; continue
            if sum(ov(d,u) for u in m.get('U',[]))>=.5*w: tot-=1; continue
            b=max([(ov(d,q),z) for z in 'PWLSO' for q in m.get(z,[])],default=(0,'-')); z=b[1] if b[0]>=.3*w else '-'
            fp[z]=fp.get(z,0)+1
            if lst is not None: lst.append((k,d,z))
    E=np.array(E) if E else np.zeros((0,4)); nm={'P':'post','W':'wall','L':'limb','S':'shrub','O':'other','-':'nothing'}
    return dict(found=[f'{a}/{b}' for a,b in F.values()],seen=[round(100*SE[q]/max(1,F[q][1])) for q in SZ],pct=[round(100*a/max(1,b)) for a,b in F.values()],false=sum(fp.values()),per_row=round(sum(fp.values())/len(rows),2),good=good,kinds={nm[z]:v for z,v in sorted(fp.items(),key=lambda q:-q[1])},mid=round(float(np.median(np.abs(E[:,0]))),1) if len(E) else None,mid90=round(float(np.quantile(np.abs(E[:,0]),.9)),1) if len(E) else None,edge=round(float(np.median(np.abs(E[:,1:3]))),1) if len(E) else None,edge90=round(float(np.quantile(np.abs(E[:,1:3]),.9)),1) if len(E) else None)
def getter(f,th):
    d=json.load(open(f))
    if '/seg_' in f:
        def g(k):
            r=d['rows'][k]; return runs(np.array(r['m'])>0) if th=='win' else runs(np.array(r['p'])>th)
    elif '/clip_' in f: g=lambda k:runs(np.array(d['rows'][k])>th)
    else: g=lambda k:[tuple(r[:2]) for r in dedupe([r for r in d['rows'][k] if r[2]>=th])]
    return g,d
if __name__=='__main__':
    CT=c.cana_truth()
    for f in sorted(sys.argv[1:] or glob.glob(c.B+'out/*.json')):
        b=os.path.basename(f); ths=['win',.3,.5,.7] if b.startswith('seg_') else [.2,.3,.4,.5] if b.startswith('clip') else [.1,.15,.2,.3,.4] if b.startswith('owl') else [.2,.25,.3,.35,.4,.5]
        for th in ths:
            g,d=getter(f,th); rows=[k for k in (M if '_yard' in b else CT) if k in d['rows']]
            s=score(g,rows,None if '_yard' in b else CT); t=np.array(d['t']); print(f"{b[:-5]:24s}{str(th):5s} found {s['found']} {s['pct']} seen {s['seen']} true {s['good']} false {s['false']} ({s['per_row']}/row) {s['kinds']} mid {s['mid']}/{s['mid90']} edge {s['edge']}/{s['edge90']} px  sec {np.round(t.mean(0),1)}")
