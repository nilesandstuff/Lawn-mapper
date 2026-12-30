import csv,collections,glob,json,random
D={r[0]:r[1] for r in csv.reader(open('oidv7-class-descriptions.csv'))}
A={'Backyard','Yard','Lawn','House','Cottage','Suburb','Shed','Property','Log cabin','Residential area','Garden buildings','Porch','Deck','Neighbourhood','Farmhouse','Outhouse'}
B={'Winter':2,'Snow':2,'Trunk (Tree)':2,'Tree trunk':2,'Woodland':2,'Deciduous':2,'Forest':1,'Autumn':1,'Birch':2,'Fence':1,'Tree':1,'Woody plant':1,'Branch':1,'Freezing':1,'Wood':0,'Split-rail fence':2,'Northern hardwood forest':2,'Temperate broadleaf and mixed forest':2,'Twig':1}
BAD={'Person','Dog','Cat','Bird','Car','Close-up','Flower','Man','Woman','People','Mammal','Vehicle','Aerial photography','Skiing','Child','Castle','Palm tree','Church','Mountain','Cityscape','Skyscraper'}
L=collections.defaultdict(set)
for f in glob.glob('*human-imagelabels.csv'):
    for r in csv.reader(open(f)):
        if r[-1] in('1','1.0'): L[r[0]].add(D.get(r[2],r[2]))
print([a for a in (A|set(B)|BAD) if a not in set(D.values())])
m={}
for f,s in(('validation-images-with-rotation.csv','validation'),('test-images-with-rotation.csv','test')):
    for r in csv.DictReader(open(f)): m[r['ImageID']]=(s,r['License'],r['Thumbnail300KURL'],r['Rotation'],r['Author'],r['OriginalLandingURL'])
c=[]
for i,l in L.items():
    if i not in m or l&BAD: continue
    a=len(l&A); b=sum(B.get(x,0) for x in l)
    if (a and b>=3) or (a>=2 and b>=2): c.append((b+min(a,3),i,a,b))
c.sort(reverse=True); print(len(c),c[:3],c[-1])
json.dump([dict(id=i,split=m[i][0],lic=m[i][1],thumb=m[i][2],rot=m[i][3],author=m[i][4],page=m[i][5],lab=sorted(L[i])) for _,i,_,_ in c],open('../cand.json','w'))
