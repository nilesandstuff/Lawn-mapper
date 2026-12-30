import json,cv2,numpy as np,os,sys
R1={0:.5,1:.4,4:.35,5:.45,8:.4,9:.3,15:.35,27:.35,33:.5,37:.3,45:.35,46:.55,49:.75,51:.35,52:.25,56:.3,58:.4,62:.45,63:.35,65:.5,70:.35,71:.5,74:.3,84:.5,87:.35,90:.4,93:.3,94:.3,105:.5,113:.2,144:.5,159:.3}
R2={18:.3,25:.5,33:.4,47:.5,66:.5,86:.5,91:.4,108:.15,133:.55,141:.3,150:.4,172:.15,188:.55,191:.5}
a=json.load(open('ims1.json'));b=json.load(open('ims2.json'))
E={'A37':.68,'A45':.70,'A27':.80,'A46':.75,'A62':.72,'A84':.13,'A94':.1,'A113':.32,'A159':.8,'A90':.75,'A52':.45,'A63':.78,'A9':.55}
L=[(k+'b',(a if k[0]=='A' else b)[int(k[1:])],f) for k,f in E.items()]
os.makedirs('ph',exist_ok=True); os.makedirs('ms',exist_ok=True); meta={}
for n,x,f in L:
    im=cv2.imread(f"oi/im/{x['id']}.jpg"); s=1280/max(im.shape[:2]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
    H,W=im.shape[:2]; y=int(f*H); cv2.imwrite(f'ph/{n}.png',im)
    meta[n]=dict(row=y,W=W,H=H,lic=x['lic'],author=x['author'],page=x['page'],id=x['id'])
    y0=max(0,y-75); st=im[y0:y0+150]
    half=(W+1)//2; parts=[]
    for h in range(2):
        c0=0 if h==0 else W-half; p=cv2.resize(st[:,c0:c0+half],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
        ry=(y-y0)*2
        for c in range(0,p.shape[1],10): cv2.line(p,(c,ry),(c+1,ry),(0,0,255),1)
        bar=np.full((26,p.shape[1],3),255,np.uint8)
        for v in range((c0+9)//10*10,c0+half,10):
            u=(v-c0)*2; L_=12 if v%50==0 else 5
            cv2.line(bar,(u,0),(u,L_),(0,0,0),1)
            if v%50==0: cv2.putText(bar,str(v),(u+2,22),0,.42,(0,0,200),1); cv2.line(p,(u,ry-6),(u,ry+6),(0,255,255),1)
        parts+= [p,bar]
    w2=parts[0].shape[1]; sm=cv2.resize(im,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA); cv2.line(sm,(0,int(y*.42)),(sm.shape[1],int(y*.42)),(0,0,255),1)
    if sm.shape[1]<w2: sm=cv2.copyMakeBorder(sm,0,0,0,w2-sm.shape[1],cv2.BORDER_CONSTANT)
    cv2.putText(sm,n,(w2-120,40),0,1,(0,255,0),2)
    cv2.imwrite(f'ms/{n}.jpg',np.vstack([sm[:,:w2]]+parts),[1,85])
json.dump(meta,open('metab.json','w'),indent=1); print(len(meta))
