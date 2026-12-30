import sys,cv2,numpy as np,torch,time
sys.path.insert(0,'../trial'); sys.path.insert(0,'/tmp/claude-0/s/403355641628/scratchpad/d698/trial')
import common as c, mit, lite
torch.set_num_threads(4); N=mit.Net(c.B+'w/goose/seg.safetensors'); L=lite.Net(c.B+'w/goose/pplite.safetensors')
def bl(im,s):
    g=np.random.default_rng(s); n=7; a=g.uniform(0,3.14); k=np.zeros((n,n),np.float32); cv2.line(k,(int(round(3-3*np.cos(a))),int(round(3-3*np.sin(a)))),(int(round(3+3*np.cos(a))),int(round(3+3*np.sin(a)))),1.); k/=k.sum(); x=cv2.GaussianBlur(cv2.filter2D(im,-1,k),(0,0),1.); return cv2.imdecode(cv2.imencode('.jpg',x[:,:,::-1],[1,60])[1],1)[:,:,::-1].copy()
for i,(nm,im,rows) in enumerate(c.yard()):
    if not rows: continue
    x=bl(im,i)
    for s in (.5,1.): cv2.imwrite(f'b/seg_{nm}_{s}.png',(N(mit.prep(x,s)).softmax(1)[0][28].numpy()*255).astype('uint8'))
    cv2.imwrite(f'b/lite_{nm}_1.0.png',(L(lite.prep(x,1.)).softmax(1)[0][28].numpy()*255).astype('uint8'))
