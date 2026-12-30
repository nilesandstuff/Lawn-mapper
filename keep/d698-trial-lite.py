# GOOSE's own small net (PP-LiteSeg B, MIT weights), written plainly; plain tensors read with weights_only
import json,sys,time,cv2,numpy as np,torch,torch.nn.functional as F
import common as c
class Net:
    def __init__(s,p):
        from safetensors.torch import load_file; s.d={k:v.float() for k,v in load_file(p).items()}; s.used=set()
    def g(s,k): s.used.add(k); return s.d[k]
    def cb(s,x,k,st=1,act=True):
        w=s.g(k+'.seq.conv.weight'); gr=x.shape[1]//w.shape[1]
        x=F.conv2d(x,w,None,st,w.shape[-1]//2,1,gr)
        x=F.batch_norm(x,s.g(k+'.seq.bn.running_mean'),s.g(k+'.seq.bn.running_var'),s.g(k+'.seq.bn.weight'),s.g(k+'.seq.bn.bias'),False,0,1e-5)
        return F.relu(x) if act else x
    def stdc(s,x,k,st):
        x=s.cb(x,k+'.conv_list.0'); o=[x if st==1 else F.avg_pool2d(x,3,2,1)]
        if st==2: x=s.cb(x,k+'.conv_list.1.0',2,False); x=s.cb(x,k+'.conv_list.1.1')
        else: x=s.cb(x,k+'.conv_list.1')
        o.append(x)
        for i in(2,3): x=s.cb(x,f'{k}.conv_list.{i}'); o.append(x)
        return torch.cat(o,1)
    def __call__(s,x):
        with torch.inference_mode():
            b='encoder.backbone.stages.block_'; x=s.cb(x,b+'s2.0',2); x=s.cb(x,b+'s4.0',2); f=[]
            for n,m in(('s8',4),('s16',5),('s32',3)):
                for i in range(m): x=s.stdc(x,f'{b}{n}.{i}',2 if i==0 else 1)
                f.append(x)
            y=0
            for i,p in enumerate((1,2,4)): y=y+F.interpolate(s.cb(F.adaptive_avg_pool2d(x,p),f'encoder.context_branches.{i}.1'),size=x.shape[2:],mode='bilinear',align_corners=False)
            y=s.cb(y,'encoder.context_conv_out'); f=[s.cb(z,f'encoder.proj_convs.{i}') for i,z in enumerate(f)]
            for j,(u,k) in enumerate(((1,f[2]),(2,f[1]),(2,f[0]))):
                if u>1: y=F.interpolate(y,scale_factor=u,mode='bilinear',align_corners=False)
                a=torch.cat([y.mean(1,True),y.max(1,True)[0],k.mean(1,True),k.max(1,True)[0]],1); n=f'decoder.up_stages.{j}'
                a=torch.sigmoid(s.cb(s.cb(a,n+'.conv_atten.0'),n+'.conv_atten.1',1,False)); y=s.cb(y*a+k*(1-a),n+'.conv_out')
            y=s.cb(y,'seg_head.0.seg_head.0'); y=F.conv2d(y,s.g('seg_head.0.seg_head.2.weight'),s.d.get('seg_head.0.seg_head.2.bias')); s.used.add('seg_head.0.seg_head.2.bias')
            return F.interpolate(y,scale_factor=8,mode='bilinear',align_corners=False)
def prep(im,sc):
    H,W=im.shape[:2]; h,w=[max(64,round(v*sc/64)*64) for v in(H,W)]
    return torch.from_numpy(cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR).astype('float32')/255).permute(2,0,1)[None]
if __name__=='__main__':
    st,sc=sys.argv[1],float(sys.argv[2]); torch.set_num_threads(2); N=Net('w/goose/pplite.safetensors'); out={'rows':{},'t':[]}; first=1
    for nm,im,rows in (c.yard() if st=='yard' else c.cana()):
        H,W=im.shape[:2]; x=prep(im,sc); t=time.time(); l=N(x); out['t'].append(round(time.time()-t,2)); p=l.softmax(1)[0]
        if first:
            first=0; r=[k for k in N.d if k not in N.used and 'num_batches' not in k]; print('unused',len(r),r[:5]); print('numbers',sum(v.numel() for k,v in N.d.items() if 'running' not in k)/1e6)
        h,w=p.shape[1:]; pt=p[28].numpy(); o=l[0].clone(); o[28]=-99; mg=(l[0,28]-o.max(0)[0]).numpy()
        if st=='yard': cv2.imwrite(f'out/lite_{nm}_{sc}.png',(pt*255).astype('uint8'))
        for q,y in rows.items():
            v=min(max((y+.5)/H*h-.5,0),h-1.001); i=int(v); f=v-i; X=(np.arange(W)+.5)/W*w-.5; g=lambda A:np.interp(X,np.arange(w),A[i]*(1-f)+A[i+1]*f)
            out['rows'][q]=dict(p=[round(float(z),3) for z in g(pt)],m=[round(float(z),2) for z in g(mg)])
    json.dump(out,open(f'out/seg_{st}_lite{sc}.json','w')); print(st,sc,np.mean(out['t']))
