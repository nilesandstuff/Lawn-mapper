import re
s=open('finder.py').read()
# photos' own spans; what is out of them is not outlined
s=s.replace('s = np.array(s, float).reshape(-1, 5); P.append(','s = np.array(s, float).reshape(-1, 5); sp_ = (-.31 + g.exponential(.015), .31 - g.exponential(.015)); s = s[(s[:, 0] - s[:, 1] / 2 > sp_[0]) & (s[:, 0] + s[:, 1] / 2 < sp_[1])]; P.append(')
s=s.replace('span=(-.31, .31)','span=sp_')
for f in ('sc2','best2','tracks','asked'):
    pass
s=s.replace('cx, cy, m, SS, SP','cx, cy, m, lo, hi, SS, SP').replace('if abs(b) > .29: continue','if b < lo[p] + .02 or b > hi[p] - .02: continue')
s=s.replace('(q.arg[0], q.arg[1], q.arg[2], q.SS, q.SP)','(q.arg[0], q.arg[1], q.arg[2], q.arg[3], q.arg[4], q.SS, q.SP)')
s=s.replace('(np.abs(TV.wrap(az - q.arg[2])) < .29)','(TV.wrap(az - q.arg[2]) > q.arg[3] + .02) & (TV.wrap(az - q.arg[2]) < q.arg[4] - .02)')
open('finder.py','w').write(s)
r=open('run2.py').read()
r=r.replace('for d in range(2)] for k, h in enumerate(NULLS)}\n    def','for d in range(5)] for k, h in enumerate(NULLS)}\n    def').replace('range(1 if leave >= 0 else 2)','range(5 if leave < 0 else 3)').replace('for x in BARS if x <= t and','for x in BARS if 15 <= x <= t and')
open('run2.py','w').write(r)
