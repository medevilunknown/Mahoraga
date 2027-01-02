from partial import *
from itertools import combinations
wide=tuple(p^e for p in RULES for e in [0]+[1<<i for i in range(16)]+[(1<<i)|(1<<j) for i,j in combinations(range(16),2)])
assert len(set(wide))==4384
masks=[sum(bit(p,i)<<j for j,p in enumerate(wide)) for i in range(16)]
def robust(obs,noise=False):
 all_bits=(1<<len(wide))-1;clean=all_bits;once=0
 for x,y in obs:
  m=masks[x] if y else all_bits^masks[x]
  once=(once&m)|(clean&~m);clean&=m
 s=clean|once if noise else clean
 if not s:return 0,0
 k=v=0
 for x,m in enumerate(masks):
  if s&m==s:v|=1<<x;k|=1<<x
  elif not s&m:k|=1<<x
 return k,v
def direct(obs):return sum(1<<x for x,y in obs),sum(y<<x for x,y in obs)
def guarded(teacher,order,weights,budget=8):
 # Keep the demand-first proposal. Reuse remaining calls for unknown popular contexts.
 obs=collect(teacher,order,weights,'weighted',budget)
 while len(obs)<budget:
  k,_=robust(obs)
  left=[x for x in order if not bit(k,x) and x not in dict(obs)]
  if not left:break
  x=max(left,key=lambda i:weights[i]);obs.append((x,teacher(x)))
 return obs
if __name__=='__main__':
 import csv
 with open('guards.csv','w') as f:
  o=csv.writer(f);o.writerow('family id mode labels correct wrong unseen hot shift'.split())
  for j,p in enumerate(ALL):
   if j%17==0:continue
   r=random.Random(j+219600)
   order=r.sample(range(16),16);hot=r.sample(range(16),16)
   w=[10 if i in hot[:4] else 1 for i in range(16)]
   second,third=r.sample([x for x in order if x!=j%17-1],2)
   both=p^(1<<second)
   for family,truth,signal in [('one',p,p),('two',both,both),('three',both^(1<<third),both^(1<<third)),('bad',p,both)]:
    teacher=lambda x:bit(signal,x)
    seq=guarded(teacher,order,w)
    for key,obs,fn in [('lookup',[(x,teacher(x)) for x in sorted(order,key=lambda a:-w[a])[:8]],direct),('narrow',seq,lambda x:result(x,'weighted')),('wide',seq,robust),('cautious',seq,lambda x:robust(x,True))]:
     k,v=fn(obs);err=(v^truth)&k;hit=k^err
     def score(pool):return hit.bit_count()+9*sum(bit(hit,x) for x in pool)
     o.writerow([family,j,key,len(obs),hit.bit_count(),err.bit_count(),(k&~direct(obs)[0]).bit_count(),score(hot[:4]),score(hot[4:8])])
