import sys,os,json; sys.argv=['x']; os.chdir('/tmp/claude-0/s/403355641628/scratchpad/d698/design'); sys.path.insert(0,'.')
A='/tmp/claude-0/s/403355641628/scratchpad/d698/settle/'
src=open('ps2.py').read()
src=src.replace("(('sharp',B+'out/'),('blur','b/'))","(('phonenarrow',A+'phonenarrow/'),('phoneshake',A+'phoneshake/'))").replace("for k in('half','full','lite')","for k in('half',)").replace("; P['mean']=(P['half']+P['full'])/2; P['max']=np.maximum(P['half'],P['full'])","").replace("if tag=='sharp' and s in('full','max','mean')","if 1")
src=src.replace("az,S,Q,ok=bands(y,g,P,w,h); px=","az,S,Q,ok=bands(y,cv2.imread(d+f'grey_{n}.png',0),P,w,h); px="); assert "grey_" in src
exec(src)
json.dump({'|'.join(k):v for k,v in R.items()},open(A+'R.json','w'))
