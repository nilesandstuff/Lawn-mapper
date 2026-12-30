import json
b,s,n="brushy111","busy112","bare104"
json.dump([[b,.5,.2,"stick",3,0],[s,.5,.2,"stick",3,0],[b,.35,.4,"stick",3,0],[s,.35,.4,"stick",3,0],[b,.65,.4,"stick",3,0],[s,.65,.4,"stick",3,0],[n,.5,.2,"stick",3,1],[n,.5,1,"stick",3,1],[n,.5,1,"random",3,1],[b,.35,1,"random",3,1],[s,.2,.2,"stick",3,0],[b,.2,.2,"stick",3,0]],open("g4.json","w"))
