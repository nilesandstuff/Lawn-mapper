import sys; sys.path.insert(0,"/home/user/Lawn-mapper/scan/tools")
import numpy as np, edges as ED
x0,n1,st=0.,10.,.5
def go(name,f,z):
    T=np.array([[f(x0+c*st,n1-r*st) for c in range(40)] for r in range(60)],float); xs=np.arange(3,15,.3); F=dict(Q=np.c_[xs,np.zeros(len(xs))],N=np.tile([0.,-1.],(len(xs),1))); q=ED.beside_roof(F,np.ones(len(xs),bool),np.zeros(len(xs)),np.full(len(xs),z),(T,x0,n1,st,st)); print(name,"out",np.round(q["out"]).tolist() if q["out"] else None,"high",np.round(q["high"]).tolist() if q["high"] else None,"none",q["none"])
nan=np.nan
go("eave right, a porch roof 3 ft lower outside",lambda e,n:3+n*.4 if n>=0 else 2.1+n*.1 if n>-2.4 else nan,3.)
go("upper eave right, the lower roof goes on outside, a storey down",lambda e,n:5.6+n*.4 if n>=0 else 2.9+n*.3 if n>-3 else nan,5.6)
go("line false, 5 ft inside on an upper wall's trim",lambda e,n:3+(n+2.5)*.4 if n>-2.5 else nan,5.)
go("line false, 5 ft OUT on an awning or a beam",lambda e,n:3+(n-1.5)*.4 if n>=1.5 else nan,2.4)
go("line false, 3 ft out",lambda e,n:3+(n-1)*.4 if n>=1 else nan,2.6)
