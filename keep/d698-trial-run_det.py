# usage: run_det.py model(gdt|gdb|owl) set(yard|cana) mode(full|tile) prompt(one|many) [n]
import sys,json,time,numpy as np,torch,cv2,os
import common as c
from PIL import Image
from transformers import AutoProcessor,AutoModelForZeroShotObjectDetection,Owlv2Processor,Owlv2ForObjectDetection,Sam2Model,Sam2Processor
torch.set_num_threads(4)
mo,se,md,pr=sys.argv[1:5]; EXT=0; N=int(sys.argv[5]) if len(sys.argv)>5 else 10**9
ST=int(os.environ.get('ST','2'))
PH=['tree trunk'] if pr=='one' else ['tree trunk','fence post','utility pole','tree branch','house wall','bush']
W=c.B+'w/'
if mo=='owl':
    P=Owlv2Processor.from_pretrained(W+'owlv2-base-patch16-ensemble'); D=Owlv2ForObjectDetection.from_pretrained(W+'owlv2-base-patch16-ensemble').eval()
else:
    q=W+{'gdt':'grounding-dino-tiny','gdb':'grounding-dino-base'}[mo]; P=AutoProcessor.from_pretrained(q); D=AutoModelForZeroShotObjectDetection.from_pretrained(q).eval()
    txt=' '.join(p+'.' for p in PH); enc=P.tokenizer(txt,return_offsets_mapping=True); spans=[]; o=0
    for p in PH:
        a=txt.index(p,o); b=a+len(p); o=b; spans.append([i for i,(x,y) in enumerate(enc['offset_mapping']) if y>x and x>=a and y<=b])
SP=Sam2Processor.from_pretrained(W+'sam2.1-hiera-small'); S=Sam2Model.from_pretrained(W+'sam2.1-hiera-small').eval()
@torch.inference_mode()
def det(im,th):
    H,Wd=im.shape[:2]
    if mo=='owl':
        i=P(text=[['a photo of a '+p for p in PH]],images=Image.fromarray(im),return_tensors='pt'); r=D(**i); s=r.logits[0].sigmoid().numpy(); b=r.pred_boxes[0].numpy(); L=max(H,Wd); sc=(L,L)
    else:
        i=P(images=Image.fromarray(im),text=txt,return_tensors='pt'); r=D(**i); l=r.logits[0].sigmoid().numpy(); s=np.stack([l[:,t].max(1) for t in spans],1); b=r.pred_boxes[0].numpy(); sc=(Wd,H)
    k=((s.argmax(1)==0)|(pr=='all'))&(s[:,0]>th); s,b=s[k,0],b[k]
    b=np.stack([(b[:,0]-b[:,2]/2)*sc[0],(b[:,1]-b[:,3]/2)*sc[1],(b[:,0]+b[:,2]/2)*sc[0],(b[:,1]+b[:,3]/2)*sc[1]],1).clip(0,[Wd,H,Wd,H])
    o=np.argsort(-s); K=[]
    for j in o:
        if all(iou(b[j],b[t])<.7 for t in K): K.append(j)
    K=K[:80]; return b[K],s[K]
def iou(a,b):
    w=min(a[2],b[2])-max(a[0],b[0]); h=min(a[3],b[3])-max(a[1],b[1])
    if w<=0 or h<=0: return 0
    return w*h/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-w*h+1e-9)
@torch.inference_mode()
def sam(im,b):
    i=SP(images=Image.fromarray(im),return_tensors='pt'); e=S.get_image_embeddings(i['pixel_values']); out=[]
    for k in range(0,len(b),32):
        q=SP(images=Image.fromarray(im),input_boxes=[b[k:k+32].tolist()],return_tensors='pt')
        r=S(image_embeddings=e,input_boxes=q['input_boxes'],multimask_output=False); out.append(r.pred_masks[0,:,0].numpy())
    return np.concatenate(out)
TH=.1 if mo=='owl' else .15
out={'rows':{},'boxes':{},'t':[]}
for n,(nm,im,rows) in enumerate(c.yard() if se=='yard' else c.cana()):
    if n%ST: continue
    if n>=N: break
    H,Wd=im.shape[:2]; R={k:[] for k in rows}; BX=[]; td=ts=0
    for x0,y0,x1,y1 in (c.tiles(Wd,H) if md=='tile' else [(0,0,Wd,H)]):
        t=im[y0:y1,x0:x1]; a=time.time(); b,s=det(t,TH); td+=time.time()-a
        if not len(b): continue
        a=time.time(); m=sam(t,b); ts+=time.time()-a; h,w=t.shape[:2]
        for bb,sc,mm in zip(b,s,m):
            BX.append([round(float(v),1) for v in (bb[0]+x0,bb[1]+y0,bb[2]+x0,bb[3]+y0)]+[round(float(sc),3)])
            for k,y in rows.items():
                if not(y0<=y<y1) or not(bb[1]+y0<=y<=bb[3]+y0): continue
                # one row of the mask, read between the coarse mask's rows and columns
                v=(y-y0+.5)/h*mm.shape[0]-.5; f=min(max(v,0),mm.shape[0]-1.001); i=int(f); l=mm[i]*(1-f+i)+mm[i+1]*(f-i)
                g=np.interp((np.arange(w)+.5)/w*mm.shape[1]-.5,np.arange(mm.shape[1]),l)>0
                g[:max(0,int(bb[0])-3)]=0; g[int(bb[2])+3:]=0; j=np.flatnonzero(np.diff(np.r_[0,g.astype(int),0]))
                if len(j): z=j.reshape(-1,2); z=z[np.argmax(z[:,1]-z[:,0])]; e0=x0>0 and z[0]<=1; e1=x1<Wd and z[1]>=w-1; R[k].append([int(z[0])+x0,int(z[1])+x0,round(float(sc),3),int(e0 or e1)])
    out['rows'].update(R); out['boxes'][nm]=BX; out['t'].append([round(td,2),round(ts,2)]); print(nm,len(BX),out['t'][-1],flush=True)
os.makedirs(c.B+'out',exist_ok=True); json.dump(out,open(c.B+f'out/{mo}_{se}_{md}_{pr}.json','w'))
