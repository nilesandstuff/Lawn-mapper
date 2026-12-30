import sys,cv2,numpy as np,torch,time,os
sys.path.insert(0,'/tmp/claude-0/s/403355641628/scratchpad/d698/trial'); import common as c, mit
torch.set_num_threads(1); N=mit.Net(c.B+'w/goose/seg.safetensors')
def phone(im,blur=0,s=0):
    H,W=im.shape[:2]; x=cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA)
    if blur:
        g=np.random.default_rng(s); a=g.uniform(0,3.14); k=np.zeros((blur,blur),np.float32); r=blur//2; cv2.line(k,(int(round(r-r*np.cos(a))),int(round(r-r*np.sin(a)))),(int(round(r+r*np.cos(a))),int(round(r+r*np.sin(a)))),1.); x=cv2.filter2D(x,-1,k/k.sum())
    x=cv2.resize(x,(round(W*.8336),round(H*.8336)),interpolation=cv2.INTER_LINEAR)     # the page's 480 x 1067
    x=cv2.imdecode(cv2.imencode('.jpg',x[:,:,::-1],[1,80])[1],1)[:,:,::-1]
    return cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR)                              # 1280 frame of reference
def run(x,s): return N(mit.prep(x,s)).softmax(1)[0][28].numpy()
def tiled(x,s,w=580):
    H,W=x.shape[:2]
    if W<=w: return cv2.resize(run(x,s),(W,H))
    n=int(np.ceil((W-w)/350))+1; st=[round(i*(W-w)/(n-1)) for i in range(n)]; out=np.zeros((H,W),np.float32); best=np.full(W,-1.)
    for a in st:
        p=cv2.resize(run(x[:,a:a+w].copy(),s),(w,H)); cen=np.minimum(np.arange(w),w-1-np.arange(w))+1.; cen=np.where((a==0)&(np.arange(w)<w/2)|(a==W-w)&(np.arange(w)>w/2),1e9,cen); q=np.flatnonzero(cen>best[a:a+w]); out[:,a+q]=p[:,q]; best[a+q]=cen[q]
    return out
for v in ('phonenarrow','phoneshake'): os.makedirs(v,exist_ok=True)
for i,(nm,im,rows) in enumerate(c.yard()):
    if not rows: continue
    t=time.time(); P=phone(im); S=phone(im,5,i)
    for s in (.5,):
        for v,x,f in (('phonenarrow',P,tiled),('phoneshake',S,tiled)): cv2.imwrite(f'{v}/seg_{nm}_{s}.png',(f(x,s)*255).astype('uint8'))
    print(nm,round(time.time()-t,1),flush=True)
