src=open('ps.py').read().split('R={}')[0]; exec(src)
T=B
def prob(d,n,kind,w,h):
    f={'half':f'seg_{n}_0.5.png','full':f'seg_{n}_1.0.png','lite':f'lite_{n}_1.0.png'}[kind]; a=cv2.imread(d+f,0); return cv2.resize(a.astype(np.float32)/255,(w,h),interpolation=cv2.INTER_LINEAR)
def merged(rs,st):
    "runs; and the painted stripes that lie inside a run at least 1.5 times as wide"
    return rs+[s for s in nms(st) if any(s[0]>r[0]-.004 and s[1]<r[1]+.004 and (r[1]-r[0])>1.5*(s[1]-s[0]) for r in rs)]
R={}
for n in meta:
    im=cv2.imread(B+f'ph/{n}.png',0); H,W=im.shape; h,w=H//2,W//2; g=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    r={n:meta[n]['row']} if n in M else {}
    if n+'b' in M: r[n+'b']=mb[n+'b']['row']
    if not r: continue
    for tag,d in(('sharp',B+'out/'),('blur','b/')):
        P={k:prob(d,n,k,w,h) for k in('half','full','lite')}; P['mean']=(P['half']+P['full'])/2; P['max']=np.maximum(P['half'],P['full'])
        for k,y in r.items():
            az,S,Q,ok=bands(y,g,P,w,h); px=lambda L:[(int(round(a*F*2+w)),int(round(b*F*2+w))) for a,b,*_ in L]
            for s in Q:
                rs=runs2(az,Q[s],ok); R.setdefault((tag,'runs '+s),{})[k]=px(rs)
                if tag=='sharp' and s in('full','max','mean'): R.setdefault((tag,f'runs+stripes in merged {s}'),{})[k]=px(merged(rs,stripes(az,S,Q[s],ok,.8)))
def wide(D,lo=14):
    f=n=0;po=pc=0;sh=[]
    for k in M:
        for t in M[k]['T']:
            q=t[1]-t[0]
            if q<lo: continue
            n+=1; f+=any(abs(d[0]+d[1]-t[0]-t[1])/2<=max(3,.25*q) and .5<=(d[1]-d[0])/q<=2 for d in D[k])
        for p in M[k].get('P',[]):
            q=p[1]-p[0]
            if 6<=q<=150: po+=1; pc+=any(ev.ov(d,p)>.5*q and (d[1]-d[0])<2.5*q for d in D[k])
    return f'{f}/{n}={f/n:.2f} posts called {pc}/{po}'
for q,D in R.items():
    s=ev.score(lambda k:D[k],list(M)); print(f"{q[0]:6s}{q[1]:30s} {s['pct']} 14px+ {wide(D)} true {s['good']} false {s['false']} {s['per_row']} {s['kinds']} mid {s['mid']}/{s['mid90']} edge {s['edge']}/{s['edge90']} n/row {np.mean([len(D[k]) for k in M]):.1f}")
