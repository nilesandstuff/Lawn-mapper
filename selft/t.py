import sys; sys.path.insert(0,'/home/user/Lawn-mapper/scan/tools')
import numpy as np, json, os, tempfile, tie_plans as T
d=tempfile.mkdtemp(); n=400
for x in '12':
    os.makedirs(f'{d}/raw-{x}'); a=np.zeros((n,10),'<f4'); a[:,0]=np.arange(n)*.5; a[:,1]=np.arange(n)*.3; a.tofile(f'{d}/raw-{x}/track-0000.bin')
W=lambda tx,sd=False:[dict(c=c,M=dict(theta=0,tx=tx,ty=0,s=1),**({'sd':(None if c>60 else .1)} if sd else {})) for c in range(0,121,15)]
for nm in('start','laid'):
    for x in '12':
        os.makedirs(f'{d}/plan-{nm}/{x}'); L=nm=='laid'
        json.dump(dict(v=1,by='the walks together' if L else 'the reference',windows=W(0 if x=='1' else (.1 if L else 1),L)),open(f'{d}/plan-{nm}/{x}/onref.json','w'))
t=np.linspace(5,190,60); P=np.zeros((60,3))
np.savez(d+'/t.npz',walks=np.array(['1','2']),wa=np.zeros(60,int),wb=np.ones(60,int),ta=t,tb=t[::-1],Pa=P,Pb=P)
T.main(d+'/t.npz',d,['start','laid'],['1','2'])
