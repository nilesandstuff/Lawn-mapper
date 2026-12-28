# as slab.py, by the share of each half-metre cell that is roof (what the light reads); the lidar's edge short by `lost` in (0: right), a metre column a roof over half
import numpy as np
r=np.random.default_rng(2); FT=3.28084; S=2; sub=10; n=26
g=(np.arange(n*S*sub)+.5)/(S*sub)-n/2; X,Y=np.meshgrid(g,g); cov=lambda a,k:a.reshape(a.shape[0]//k,k,a.shape[1]//k,k).mean((1,3))
def one(bias,sd,lost):
    th=r.uniform(0,np.pi/2); off=r.uniform(-.5,.5); c,s=np.cos(th),np.sin(th); d=X*c+Y*s-off; t=-X*s+Y*c; L=cov((np.abs(t)<8).astype(float),sub)
    e=bias+sd*r.standard_normal(); true=cov((d<0)*1.,sub); lid=np.kron(cov((d<-lost)*1.,S*sub)>.5,np.ones((S,S)))
    line=cov((d<e)*1.,sub); v1=np.maximum(lid,line); near=cov((np.abs(d-e)<1.5)*1.,sub)>0; v2=np.where(near,line,lid)
    return np.array([(np.abs(a-true)*L).sum() for a in (lid,v1,v2)])*.25*FT*FT/(16*FT)*100
print("roof wrong, sq ft per 100 ft of edge: lidar alone / adds only / both ways")
for lost in (0,12,24,36):
  for b,sd in ((0,0),(0,4),(0,8),(0,12),(4,4),(-4,4),(8,4),(36,0)):
    m=np.mean([one(b/39.37,sd/39.37,lost/39.37) for _ in range(120)],0); print(f"  lidar short {lost:2d} in, line off {b:+3d} give or take {sd:2d}: {m[0]:4.0f} / {m[1]:4.0f} / {m[2]:4.0f}")
