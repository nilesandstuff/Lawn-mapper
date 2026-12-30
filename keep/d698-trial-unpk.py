# opens a whole-model pickle with torch.load weights_only=True and INERT stub classes only: none of the file's own classes or functions run
import torch,sys
from safetensors.torch import save_file
def mk(name):
    class S(dict):
        def __init__(s,*a,**k): pass
        def __hash__(s): return id(s)
        def __setstate__(s,st): s.__dict__.update(st if isinstance(st,dict) else {'_st':st})
        def __setitem__(s,k,v): pass
        def __call__(s,*a,**k): return None
    S.__name__=name.split('.')[-1]; S.__qualname__=S.__name__; S.__module__=name.rsplit('.',1)[0]; return S
def load(p):
    g=torch.serialization.get_unsafe_globals_in_checkpoint(p)
    for n in g: assert n.split('.')[0] in('torch','mmseg','mmcv','mmdet','mmengine'),n
    with torch.serialization.safe_globals([(mk(n),n) for n in g]): return torch.load(p,map_location='cpu',weights_only=True)
def walk(m,pre=''):
    o={}; d=m.__dict__
    for k in('_parameters','_buffers'):
        for n,t in (d.get(k) or {}).items():
            if t is not None and n not in(d.get('_non_persistent_buffers_set')or()): o[pre+n]=t.detach().clone().contiguous()
    for n,c in (d.get('_modules') or {}).items():
        if c is not None: o.update(walk(c,pre+n+'.'))
    return o
if __name__=='__main__':
    for f in sys.argv[1:]:
        m=load(f); 
        if isinstance(m,dict): print({k:type(v) for k,v in m.items()}); m=m.get('model') or m
        s=walk(m); print(f,len(s),sum(v.numel() for v in s.values())/1e6,'M')
        for k in list(s)[:8]+list(s)[-8:]: print(k,tuple(s[k].shape))
        for a in('data_preprocessor','test_cfg','num_classes'): print(a,getattr(m,a,None))
        save_file(s,f.replace('.pt','.safetensors'))
