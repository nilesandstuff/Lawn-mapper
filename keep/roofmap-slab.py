# made up: a straight eave over a metre grid. Roof cover wrong (sq ft per 100 ft of edge): the lidar's metre columns, value 1 (slab out to the line, adds only), value 2 (cells cut at the line too)
import numpy as np
r=np.random.default_rng(1); FT=3.28084; S=2; sub=10; n=30   # n metres square, half-metre cells, 5 cm samples
g=(np.arange(n*S*sub)+.5)/(S*sub)-n/2; X,Y=np.meshgrid(g,g)
def cov(a,k): return a.reshape(a.shape[0]//k,k,a.shape[1]//k,k).mean((1,3))
mid=(np.abs(g)<10)
def one(err,rule,keep):
    th=r.uniform(0,np.pi/2); off=r.uniform(-.5,.5); c,s=np.cos(th),np.sin(th); d=X*c+Y*s-off      # d<0 roof
    L=(np.abs(X*-s+Y*c)<8)                                                                  # judged along 16 m of it
    true=(d<0); lid=cov(true.astype(float),S*sub)>rule; lidF=np.kron(lid,np.ones((S,S)))
    line=cov((d<err).astype(float),sub)                                                     # the line err metres too far out (minus: in)
    v1=np.maximum(lidF,line); near=cov((np.abs(d)<1.5).astype(float),sub)>0; v2=np.where(near,line,lidF)
    up=lambda a:np.kron(a,np.ones((sub,sub)))
    out=[]
    for a in (lidF,v1,v2): e=(up(a)-true)[L]; out+= [np.clip(e,0,None).sum(),np.clip(-e,0,None).sum()]
    return np.array(out)/(S*sub)**2*FT*FT/(16*FT)*100
for rule in (.5,.25,.02):
  print(f"a metre column is roof when over {rule:.0%} of it is:  too much / too little roof, sq ft per 100 ft of edge")
  for e in (0,4,-4,8,-8,12,-12,36,-36):
    m=np.mean([one(e/39.37,rule,0) for _ in range(60)],0); print(f"  line {e:+3d} in: lidar {m[0]:4.0f}/{m[1]:4.0f}   adds only {m[2]:4.0f}/{m[3]:4.0f}   both ways {m[4]:4.0f}/{m[5]:4.0f}")
