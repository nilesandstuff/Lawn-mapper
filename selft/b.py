import sys; sys.path.insert(0,'/home/user/Lawn-mapper/scan/tools')
import numpy as np, json, os, tempfile, ties_back as B, tie_plans as T
d=tempfile.mkdtemp(); n=400
for x in '12':
    os.makedirs(f'{d}/raw-{x}'); a=np.zeros((n,10),'<f4'); a[:,0]=np.arange(n)*.5; a[:,1]=np.arange(n)*.3; a.tofile(f'{d}/raw-{x}/track-0000.bin')
    json.dump(dict(v=1,by='the reference',windows=[dict(c=c,M=dict(theta=0,tx=0,ty=0,s=1)) for c in range(0,121,15)]),open(f'{d}/raw-{x}/onref.json','w'))
r=np.random.default_rng(1); P=np.c_[r.uniform(-30,30,(3000,2)),np.zeros(3000)]; wb=np.r_[np.ones(2500,int),np.zeros(500,int)]
np.savez(d+'/t.npz',walks=np.array(['1','2']),wa=np.zeros(3000,int),wb=wb,ta=r.uniform(5,190,3000),tb=r.uniform(5,190,3000),Pa=P,Pb=P,wild=3.,sd=np.zeros((3000,3)))
B.main(d+'/t.npz',d+'/b.npz',int(sys.argv[1]) if len(sys.argv)>1 else 0,[d+'/raw-1',d+'/raw-2'])
a,b=np.load(d+'/t.npz'),np.load(d+'/b.npz'); print(len(a['wa']),len(b['wa']),float(a['wild']),(b['wa']!=b['wb']).all(),b['sd'].shape)
X=np.array([[-20.,-20],[-20,3],[4,-9],[4,9],[np.nan,1]]); k=B.tiles(X); assert (k[:4]>=0).all() and len(set(k[:4]))==4 and k[4]==-1
of=B.shares(B.tiles(P[:2500,:2])); assert len(of)>=100 and sorted(set(of.values()))==[0,1,2,3],len(of); print('tiles',len(of))
