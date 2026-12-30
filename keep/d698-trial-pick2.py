src=open('../pick.py').read().split("c=[]")[0]
exec(src)
T={'Trunk (Tree)','Woodland','Deciduous','Northern hardwood forest'}; W={'Winter','Snow','Autumn','Fence','Split-rail fence','Backyard','Yard','Lawn','Garden','Park','Fence Post'}
old={x['id'] for x in json.load(open('../cand1.json'))}
c=[]
for i,l in L.items():
    if i not in m or i in old or l&(BAD|{'Water','River','Lake','Waterfall','Macro photography','Aerial photography','Black-and-white','Monochrome','Wildlife'}): continue
    a=len(l&T); b=len(l&W)
    if (a>=1 and b>=1) or (b>=2 and 'Tree' in l and len(l&W-{'Park','Garden','Lawn'})>=1): c.append((a+b,i,a,b))
c.sort(reverse=True); print(len(c))
json.dump([dict(id=i,split=m[i][0],lic=m[i][1],thumb=m[i][2],rot=m[i][3],author=m[i][4],page=m[i][5],lab=sorted(L[i])) for _,i,_,_ in c][:192],open('../cand.json','w'))
