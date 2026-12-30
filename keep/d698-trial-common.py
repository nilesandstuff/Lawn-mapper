import json,os,sys,time,cv2,numpy as np,torch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from marks import M
B='/tmp/claude-0/s/403355641628/scratchpad/d698/trial/'
meta=json.load(open(B+'meta.json')); mb=json.load(open(B+'metab.json'))
def yard():
    "name, rgb image, rows {key: y}"
    for n,m in meta.items():
        im=cv2.imread(B+f'ph/{n}.png')[:,:,::-1].copy(); r={n:m['row']} if n in M else {}
        if n+'b' in M: r[n+'b']=mb[n+'b']['row']
        yield n,im,r
def cana():
    J={}
    for f in range(5):
        d=json.load(open(B+f'cana/CanaTree100/annotations/fold_0{f}/test_fold_0{f}.json'))
        for i in d['images']: J[(f,i['id'])]=i['file_name']
    for k in sorted(J,key=lambda k:J[k]):
        im=cv2.imread(B+'cana/CanaTree100/images/'+J[k])[:,:,::-1].copy(); H=im.shape[0]
        yield 'C'+J[k][6:11],im,{f'C{J[k][6:11]}_{q}':int(H*q/100) for q in(30,50,70)}
def cana_truth():
    out={}
    for f in range(5):
        d=json.load(open(B+f'cana/CanaTree100/annotations/fold_0{f}/test_fold_0{f}.json')); I={i['id']:i for i in d['images']}
        by={}
        for a in d['annotations']: by.setdefault(a['image_id'],[]).append(a)
        for i,im in I.items():
            for q in(30,50,70):
                y=int(im['height']*q/100); T=[]
                for a in by.get(i,[]):
                    s=a['segmentation']; s=json.loads(s) if isinstance(s,str) else s
                    m=np.zeros((im['height'],im['width']),np.uint8); cv2.fillPoly(m,[np.round(np.array(p).reshape(-1,2)).astype(np.int32) for p in s],1)
                    x=np.flatnonzero(m[y]); 
                    if len(x)>=6: T.append((int(x[0]),int(x[-1])+1))
                out[f"C{im['file_name'][6:11]}_{q}"]=sorted(T)
    return out
def tiles(W,H,s=640,ov=160):
    def ax(L):
        if L<=s: return [0]
        n=int(np.ceil((L-ov)/(s-ov))); return [round(i*(L-s)/(n-1)) for i in range(n)]
    return [(x,y,min(W,x+s),min(H,y+s)) for y in ax(H) for x in ax(W)]
