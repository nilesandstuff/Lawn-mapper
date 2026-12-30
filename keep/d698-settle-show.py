import sys,json
for l in open('go.jsonl'):
    r=json.loads(l)
    if 'err' in r: print(r); continue
    print(r['a'][:3],r['st'],'bar',r['bar'],r['bar1'],'n',r['n'],'on',r['twelve'],'six',r['six'],'thing',r['thing'],'none',r['none'],'can',r['can'],'bars',r['bars'],'pl',r['places'],r['shown'],r['moved'],r['passed'],r['mpassed'],r['word'],r['shown_good'],r['s'],'s; at20',r['score']['20'],'15',r['score']['15'])
