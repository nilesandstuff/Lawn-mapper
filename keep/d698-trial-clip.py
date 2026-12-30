# CLIPSeg, whole photo or tiles; trunk chance along each mark row
import sys,json,time,numpy as np,torch,common as c
from PIL import Image
from transformers import CLIPSegProcessor,CLIPSegForImageSegmentation,CLIPTokenizer,CLIPSegConfig,ViTImageProcessor
torch.set_num_threads(4); md=sys.argv[1]; q=c.B+'w/clipseg-rd64-refined'; P=CLIPSegProcessor.from_pretrained(q); D=CLIPSegForImageSegmentation.from_pretrained(q).eval()
PR=['tree trunk','a fence post','a pole','tree branches','a house wall','a bush']; out={'rows':{},'t':[]}
for n_,(nm,im,rows) in enumerate(c.yard()):
    if md=='tile' and n_%6: continue
    H,W=im.shape[:2]; A=np.zeros((H,W),'float32'); O=np.zeros((H,W),'float32'); t0=time.time()
    for x0,y0,x1,y1 in (c.tiles(W,H,480,120) if md=='tile' else [(0,0,W,H)]):
        i=P(text=PR,images=[Image.fromarray(im[y0:y1,x0:x1])]*len(PR),padding=True,return_tensors='pt')
        with torch.inference_mode(): l=D(**i).logits.sigmoid()
        l=torch.nn.functional.interpolate(l[:,None],size=(y1-y0,x1-x0),mode='bilinear')[:,0].numpy()
        A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],l[0]); O[y0:y1,x0:x1]=np.maximum(O[y0:y1,x0:x1],l[1:].max(0))
    out['t'].append(round(time.time()-t0,2))
    for k,y in rows.items(): out['rows'][k]=[round(float(v),3) for v in np.where(A[y]>=O[y],A[y],0)]
json.dump(out,open(c.B+f'out/clip_yard_{md}.json','w')); print(np.mean(out['t']))
