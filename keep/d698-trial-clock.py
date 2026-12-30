import torch,time,numpy as np,mit,lite,common as c
torch.set_num_threads(4); I=[im for _,im,_ in c.yard()][:9:2]
for n,N,p in(('mit-b2',mit.Net(c.B+'w/goose/seg.safetensors'),mit.prep),('pp-liteseg',lite.Net('w/goose/pplite.safetensors'),lite.prep)):
    for s in(.5,1.0):
        T=[]
        for im in I: t=time.time(); N(p(im,s)); T.append(time.time()-t)
        print(n,s,'median s',round(float(np.median(T)),2),'max',round(max(T),2))
