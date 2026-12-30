import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
c=json.load(open('cand.json')); os.makedirs('oi/im',exist_ok=True)
def g(x):
    p=f"oi/im/{x['id']}.jpg"
    if not os.path.exists(p): subprocess.run(['curl','-s','-f','-m','60','-o',p,f"https://open-images-dataset.s3.amazonaws.com/{x['split']}/{x['id']}.jpg"])
with ThreadPoolExecutor(6) as e: list(e.map(g,c[:300]))
import cv2,numpy as np
ims=[x for x in c[:300] if os.path.exists(f"oi/im/{x['id']}.jpg")]
print(len(ims))
for k in range(0,len(ims),48):
    S=np.zeros((6*160,8*220,3),np.uint8)
    for j,x in enumerate(ims[k:k+48]):
        im=cv2.imread(f"oi/im/{x['id']}.jpg")
        if im is None: continue
        s=min(218/im.shape[1],158/im.shape[0]); t=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        r,q=divmod(j,8); S[r*160:r*160+t.shape[0],q*220:q*220+t.shape[1]]=t
        cv2.putText(S,str(k+j),(q*220+3,r*160+18),0,.6,(0,0,255),2)
    cv2.imwrite(f'sheet{k//48}.jpg',S,[1,80])
json.dump(ims,open('ims.json','w'))
