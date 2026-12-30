# GOOSE-taught SegFormer-B2: trunk chance along each mark row, and the winner class; run_seg.py set scale
import sys,json,time,numpy as np,torch,cv2,mit,common as c
torch.set_num_threads(4)
se,sc=sys.argv[1],float(sys.argv[2]); N=mit.Net(c.B+'w/goose/seg.safetensors'); T=28; out={'rows':{},'t':[]}
for nm,im,rows in (c.yard() if se=='yard' else c.cana()):
    H,W=im.shape[:2]; a=time.time(); l=N(mit.prep(im,sc)); p=l.softmax(1)[0]; h,w=p.shape[1:]
    out['t'].append(round(time.time()-a,2)); arg=p.argmax(0).numpy(); pt=p[T].numpy(); lt=l[0]; oth=lt.clone(); oth[T]=-99; mg=(lt[T]-oth.max(0)[0]).numpy()
    if se=='yard': cv2.imwrite(c.B+f'out/seg_{nm}_{sc}.png',(pt*255).astype('uint8'))
    for k,y in rows.items():
        v=min(max((y+.5)/H*h-.5,0),h-1.001); i=int(v); f=v-i; X=(np.arange(W)+.5)/W*w-.5
        g=lambda A:np.interp(X,np.arange(w),A[i]*(1-f)+A[i+1]*f)
        out['rows'][k]=dict(p=[round(float(q),3) for q in g(pt)],m=[round(float(q),2) for q in g(mg)],c=[int(arg[min(h-1,int(round(v))),min(w-1,int(q))]) for q in (np.arange(W)+.5)/W*w])
json.dump(out,open(c.B+f'out/seg_{se}_{sc}.json','w')); print(se,sc,np.mean(out['t']))
