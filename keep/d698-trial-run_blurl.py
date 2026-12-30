# the taught outline again on worsened copies: half size, or 7 px shake + soft focus + hard jpeg
import lite,json,numpy as np,torch,cv2,mit,common as c,sys
torch.set_num_threads(2); N=lite.Net('w/goose/pplite.safetensors'); out={'rows':{},'t':[0]}
for nm,im,rows in c.yard():
    H,W=im.shape[:2]; k=np.zeros((7,7),'float32'); k[3]=1/7; b=cv2.GaussianBlur(cv2.filter2D(im,-1,k),(0,0),1.2); b=cv2.imdecode(cv2.imencode('.jpg',b[:,:,::-1],[1,60])[1],1)[:,:,::-1].copy()
    l=N(lite.prep(b,1.0)); p=l.softmax(1)[0]; h,w=p.shape[1:]; pt=p[28].numpy(); o=l[0].clone(); o[28]=-99; mg=(l[0,28]-o.max(0)[0]).numpy()
    for q,y in rows.items():
        v=min(max((y+.5)/H*h-.5,0),h-1.001); i=int(v); f=v-i; X=(np.arange(W)+.5)/W*w-.5; g=lambda A:np.interp(X,np.arange(w),A[i]*(1-f)+A[i+1]*f)
        out['rows'][q]=dict(p=[round(float(z),3) for z in g(pt)],m=[round(float(z),2) for z in g(mg)])
json.dump(out,open(c.B+'out/seg_yard_liteblur.json','w'))
