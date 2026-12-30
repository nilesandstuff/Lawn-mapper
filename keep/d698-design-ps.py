# painted stripes against mask runs on the public yard photos (marks of trial/marks.py)
import os,sys,json,math,cv2,numpy as np
sys.path[:0]=['/tmp/claude-0/s/403355641628/scratchpad/wt6/scan/tools','/tmp/claude-0/s/403355641628/scratchpad/d698/trial']
import trunk_vote as TV
from marks import M
import ev_np as ev
B='/tmp/claude-0/s/403355641628/scratchpad/d698/trial/'
meta=json.load(open(B+'meta.json')); mb=json.load(open(B+'metab.json')); F=447.
SL=TV.SL; DA=TV.DA; TILT=TV.TILT
def load(n):
    im=cv2.imread(B+f'ph/{n}.png',0); H,W=im.shape; h,w=H//2,W//2
    g=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); P={s:cv2.resize(cv2.imread(B+f'out/seg_{n}_{s}.png',0).astype(np.float32)/255,(w,h),interpolation=cv2.INTER_LINEAR) for s in('0.5','1.0')}
    return g,P,w,h
def bands(y,g,P,w,h):
    n=int(w/F/DA); az=(np.arange(n)+.5)*DA-w/2/F; mx=np.tile((az*F+w/2-.5).astype(np.float32),(len(SL),1)); my=np.repeat((y/2-SL*F-.5).astype(np.float32)[:,None],n,1); ok=(my>1)&(my<h-2)
    f=lambda a:cv2.remap(a.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return az,f(g),{k:f(v) for k,v in P.items()},ok
def shear(q,ok):
    "-> per lean: column means of the painted band"
    nr,n=q.shape; x=np.arange(n,dtype=np.float32); my=np.repeat(np.arange(nr,dtype=np.float32)[:,None],n,1); o=[]
    for t in TILT:
        mx=(x[None]+t*SL[:,None]/DA).astype(np.float32); a=cv2.remap(q*ok,mx,my,cv2.INTER_LINEAR); b=cv2.remap(ok.astype(np.float32),mx,my,cv2.INTER_LINEAR); o.append(a.sum(0)/np.maximum(b.sum(0),1))
    return np.stack(o)
def nms(L,ov=.15):
    K=[]
    for r in sorted(L,key=lambda r:-r[2]):
        if all(min(r[1],k[1])-max(r[0],k[0])<=ov*min(r[1]-r[0],k[1]-k[0]) for k in K): K.append(r)
    return K
def stripes(az,S,q,ok,share,side=None):
    TV.AZ=az; TV.MOST=int(24*len(az)*DA/.65); e=TV.edges_of(S,ok); s=TV.stripes_of(e); q=(q>.5).astype(np.float32); A=np.concatenate([np.zeros((len(TILT),1)),np.cumsum(shear(q,ok),1)],1); out=[]
    for b,w,l,st in s:
        k=int(np.abs(TILT-l).argmin()); i,j=[int(np.clip(round((v-az[0])/DA),0,len(az))) for v in(b-w/2,b+w/2)]
        if j<=i: continue
        In=(A[k,j]-A[k,i])/(j-i)
        if In<share: continue
        out.append((b-w/2,b+w/2,st*In))
    return out
def runs2(az,q,ok,th=.5):
    "mask runs held over the band: contiguous columns painted in most rows at the lean that parts it best"
    C=shear((q>.5).astype(np.float32),ok); out=[]
    for k in range(len(TILT)):
        for i,j in ev.runs(C[k]>th):
            m=max(2,(j-i)//3); sd=np.r_[C[k,max(0,i-m):i],C[k,j:j+m]]; out.append((az[i]-DA/2,az[j-1]+DA/2,C[k,i:j].mean()-(sd.mean() if len(sd) else 0)-.2*abs(TILT[k])))
    return nms(out)
R={}
for n in meta:
    g,P,w,h=load(n); r={n:meta[n]['row']} if n in M else {}
    if n+'b' in M: r[n+'b']=mb[n+'b']['row']
    for k,y in r.items():
        az,S,Q,ok=bands(y,g,P,w,h); Q['mean']=(Q['0.5']+Q['1.0'])/2; Q['max']=np.maximum(Q['0.5'],Q['1.0']); px=lambda L:[(int(round(a*F*2+w)),int(round(b*F*2+w))) for a,b,*_ in L]
        for s in Q:
            R.setdefault('runs '+s,{})[k]=px(runs2(az,Q[s],ok))
            for sh in(.6,.8): L=stripes(az,S,Q[s],ok,sh); R.setdefault(f'stripes {s} {sh} nms',{})[k]=px(nms(L)); R.setdefault(f'stripes {s} {sh} all',{})[k]=px(L)
        R.setdefault('6.86 all stripes',{})[k]=px([(b-w_/2,b+w_/2) for b,w_,l,st in TV.stripes_of(TV.edges_of(S,ok))])
for q,D in R.items():
    s=ev.score(lambda k:D[k],list(M)); print(f"{q:26s} {s['found']} {s['pct']} seen {s['seen']} true {s['good']} false {s['false']} {s['per_row']} {s['kinds']} mid {s['mid']}/{s['mid90']} edge {s['edge']}/{s['edge90']}")
json.dump(R,open('ps.json','w'))
