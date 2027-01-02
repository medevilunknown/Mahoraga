from guard import *
from collections import Counter
for name in ['slow2','fast2']:
 rows=list(csv.DictReader(open(name+'.csv')))
 assert len(rows)==1920
 for m in ['stable','adaptive','guarded','local']:
  c=Counter(int(r[m]) for r in rows)
  print(name,m,c[1],c[-1],c[0],c[1]-3*c[-1])
 diff=[]
 for s in range(10):
  diff.append(sum(utility(int(r['local']))-utility(int(r['adaptive'])) for r in rows if int(r['stream'])==s))
 print('local minus adaptive',diff)
 g=[Guard() for j in range(4)]
 for r in rows:
  if int(r['step'])==0:g=[Guard() for j in range(4)];past=[]
  if len(past)>=4:
   k,q=past[-4];g[k].observe(q)
  b=int(r['bucket']);q=(int(r['stable']),int(r['adaptive']))
  assert g[b].current==int(r['choice']) and (q+(0,))[g[b].current]==int(r['local'])
  past.append((b,q))
g=Guard()
for _ in range(10):g.observe((1,-1))
assert g.current==0
g=Guard.restore(g.save());assert g.current==0
for _ in range(10):g.observe((-1,1))
assert g.current==1
for _ in range(10):g.observe((-1,-1))
assert g.current==2
print('delayed replay, rollback, reload, recovery, pause passed')
