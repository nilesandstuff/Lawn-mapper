import torch,torch.nn as nn,torch.nn.functional as F
from safetensors.torch import load_file
# SegFormer MiT-B2 written out plainly for the mmseg weights (head keeps its batch norms)
class Net(nn.Module):
    def __init__(s,p):
        super().__init__(); s.w={k:v.float() for k,v in load_file(p).items()}
        s.H=[1,2,5,8]; s.sr=[8,4,2,1]; s.st=[4,2,2,2]; s.pd=[3,1,1,1]; s.n=[3,4,6,3]
    def ln(s,x,k): return F.layer_norm(x,x.shape[-1:],s.w[k+'.weight'],s.w[k+'.bias'],1e-6)
    def cbr(s,x,k):
        w=s.w; x=F.conv2d(x,w[k+'.conv.weight'],w.get(k+'.conv.bias')); return F.relu(F.batch_norm(x,w[k+'.bn.running_mean'],w[k+'.bn.running_var'],w[k+'.bn.weight'],w[k+'.bn.bias'],eps=1e-5))
    @torch.inference_mode()
    def forward(s,x):
        w=s.w; outs=[]
        for i in range(4):
            q=f'backbone.layers.{i}.0.'; x=F.conv2d(x,w[q+'projection.weight'],w[q+'projection.bias'],stride=s.st[i],padding=s.pd[i])
            B,C,H,W=x.shape; x=s.ln(x.flatten(2).transpose(1,2),q+'norm')
            for j in range(s.n[i]):
                b=f'backbone.layers.{i}.1.{j}.'; y=s.ln(x,b+'norm1'); kv=y
                if s.sr[i]>1:
                    z=F.conv2d(y.transpose(1,2).reshape(B,C,H,W),w[b+'attn.sr.weight'],w[b+'attn.sr.bias'],stride=s.sr[i]); kv=s.ln(z.flatten(2).transpose(1,2),b+'attn.norm')
                W_,b_=w[b+'attn.attn.in_proj_weight'].chunk(3),w[b+'attn.attn.in_proj_bias'].chunk(3)
                h=lambda t,k:F.linear(t,W_[k],b_[k]).reshape(B,-1,s.H[i],C//s.H[i]).transpose(1,2)
                a=F.scaled_dot_product_attention(h(y,0),h(kv,1),h(kv,2)).transpose(1,2).reshape(B,-1,C)
                x=x+F.linear(a,w[b+'attn.attn.out_proj.weight'],w[b+'attn.attn.out_proj.bias'])
                z=s.ln(x,b+'norm2').transpose(1,2).reshape(B,C,H,W)
                z=F.conv2d(z,w[b+'ffn.layers.0.weight'],w[b+'ffn.layers.0.bias']); z=F.conv2d(z,w[b+'ffn.layers.1.weight'],w[b+'ffn.layers.1.bias'],padding=1,groups=z.shape[1])
                z=F.conv2d(F.gelu(z),w[b+'ffn.layers.4.weight'],w[b+'ffn.layers.4.bias']); x=x+z.flatten(2).transpose(1,2)
            x=s.ln(x,f'backbone.layers.{i}.2').transpose(1,2).reshape(B,C,H,W); outs.append(x)
        S=outs[0].shape[2:]; o=[F.interpolate(s.cbr(t,f'decode_head.convs.{i}'),size=S,mode='bilinear',align_corners=False) for i,t in enumerate(outs)]
        o=s.cbr(torch.cat(o,1),'decode_head.fusion_conv'); return F.conv2d(o,w['decode_head.conv_seg.weight'],w['decode_head.conv_seg.bias'])
def prep(im,scale=1.):
    import cv2,numpy as np
    H,W=im.shape[:2]; h,w=[max(32,round(t*scale/32)*32) for t in(H,W)]
    x=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR).astype('float32'); x=(x-[123.675,116.28,103.53])/[58.395,57.12,57.375]
    return torch.from_numpy(x.astype('float32')).permute(2,0,1)[None]
NAMES="undefined,traffic_cone,snow,cobble,obstacle,leaves,street_light,bikeway,ego_vehicle,pedestrian_crossing,road_block,road_marking,car,bicycle,person,bus,forest,bush,moss,traffic_light,motorcycle,sidewalk,curb,asphalt,gravel,boom_barrier,rail_track,tree_crown,tree_trunk,debris,crops,soil,rider,animal,truck,on_rails,caravan,trailer,building,wall,rock,fence,guard_rail,bridge,tunnel,pole,traffic_sign,misc_sign,barrier_tape,kick_scooter,low_grass,high_grass,scenery_vegetation,sky,water,wire,outlier,heavy_machinery,container,hedge,barrel,pipe,tree_root,military_vehicle".split(',')
