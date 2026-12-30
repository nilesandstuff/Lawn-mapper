import re
s=open('marksheet.py').read()
i=s.index("L=["); j=s.index("os.makedirs")
s=s[:i]+"""E={'A37':.68,'A45':.70,'A27':.80,'A46':.75,'A62':.72,'A84':.13,'A94':.1,'A113':.32,'A159':.8,'A90':.75,'A52':.45,'A63':.78,'A9':.55}
L=[(k+'b',(a if k[0]=='A' else b)[int(k[1:])],f) for k,f in E.items()]
"""+s[j:].replace("json.dump(meta,open('meta.json','w')","json.dump(meta,open('metab.json','w')")
open('marksheetb.py','w').write(s)
