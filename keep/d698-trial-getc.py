import json,urllib.request,urllib.parse,time,os,sys
UA={'User-Agent':'photo-trial/0.1 (research script)'}
Q=["backyard winter trees fence","back yard snow house trees","backyard bare trees","wooded lot house winter","house in woods winter bare trees","leafless trees suburban yard","suburban house November trees lawn","wooden fence bare trees yard","residential street winter bare trees houses","wooded backyard","yard after snowfall trees","cabin in woods winter snow trees","fence posts woods winter","garden in winter bare trees house","front yard trees leaf fall house","shed in backyard trees","suburban woods winter New England","hardwood forest winter brush saplings","wooded hillside house leafless","split rail fence woods winter","deck backyard winter trees","mailbox post trees house winter"]
seen={}
for q in Q:
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=20,prop='imageinfo',iiprop='url|size|extmetadata|mime',iiurlwidth=330))
    for t in range(4):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40)); break
        except Exception as e: print(e); time.sleep(5)
    for p in d.get('query',{}).get('pages',{}).values():
        i=p['imageinfo'][0]
        if i['mime']!='image/jpeg' or max(i['width'],i['height'])<1280: continue
        seen[p['title']]=dict(url=i['url'],thumb=i['thumburl'],w=i['width'],h=i['height'],lic=i['extmetadata'].get('LicenseShortName',{}).get('value'),q=q)
    time.sleep(1)
print(len(seen)); json.dump(seen,open('cand.json','w'),indent=1)
