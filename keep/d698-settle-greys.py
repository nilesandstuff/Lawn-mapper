import sys,cv2,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/403355641628/scratchpad/d698/trial'); import common as c
src=open('mkp.py').read(); exec(src[src.index('def phone'):src.index('def run')])
for i,(nm,im,rows) in enumerate(c.yard()):
    if not rows: continue
    for v,x in (('phonenarrow',phone(im)),('phoneshake',phone(im,5,i))):
        g=cv2.cvtColor(x[:,:,::-1].copy(),cv2.COLOR_BGR2GRAY); cv2.imwrite(f'{v}/grey_{nm}.png',cv2.resize(g,(g.shape[1]//2,g.shape[0]//2),interpolation=cv2.INTER_AREA))
