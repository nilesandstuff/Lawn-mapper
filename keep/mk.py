import sys,json,gzip,numpy as np; sys.path.insert(0,'/home/user/Lawn-mapper/scan/tools'); import asked as A
X,L=A._made(); P,C,w,s=X[:,:3],X[:,3:6],X[:,6].astype(int),X[:,7].astype(int); R=A.ask(P,C,w,s,L); sh=A.share(R)
for nm,Q,S_ in (('old',P,None),('new',P+np.where((np.nan_to_num(sh)>=.5)[:,None],A.settled(R),0),sh)):
    n=len(Q); h=dict(v=3,over=True,seen=True,at='2026-12-25T17:00:00Z',middle=[0,0],vox=.076,n=n,walks=[dict(id=str(q),n=int((w==q).sum()),built=True) for q in range(3)],kinds=[],grid=dict(i0=-20,j0=-20,w=40,h=40,cellM=.3048),planes=[])
    if S_ is not None: h['asked']=True
    pad=lambda b:b+b'\0'*(-len(b)%4); hb=json.dumps(h).encode(); k=X[:,11].astype(int); col=np.array([[90,160,70,1],[200,120,90,8],[240,230,120,8]],np.uint8)[k]
    b=pad(b'MCL1'+np.uint32(len(hb)).tobytes()+hb)+pad(np.round(np.clip(Q,-300,300)*100).astype('<i2').tobytes())+pad(col.tobytes())+pad(np.where(k==0,1,2).astype(np.uint8).tobytes())+pad(bytes(1600))+pad(bytes(1600))+pad(np.clip(np.round(P[:,2]*10),0,255).astype(np.uint8).tobytes())+pad(np.full(n,9,np.uint8).tobytes())
    if S_ is not None: b+=pad(np.where(np.isnan(S_),255,np.round(np.nan_to_num(S_)*200)).astype(np.uint8).tobytes())
    gzip.open(f'{sys.argv[1]}/{nm}.bin','wb').write(b)
