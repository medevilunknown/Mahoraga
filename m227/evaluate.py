from watch import *
from collections import Counter
W=np.load('gate.npy')
kinds=['useful','copy','drift','edited','shift','mimic']
modes=['original','gate','recheck','both']
def decide(shown,s,q):
 p,log,score=predict(W,shown,s,q)
 # If the secondary contradicts itself the modeled single transient fault is already used.
 proposal=[p,p if score>=.90 else None]
 checks=log.copy()
 if p is not None:
  while len(checks)<6:
   # Probe a setting with strongest report disagreement with p. Prefer distinct settings.
   x=max(shown,key=lambda i:(not any(i==u for u,y in checks),sum((v^p)>>i&1 for v in s)))
   checks.append((x,q(len(checks),x)))
  valid=sum((p>>x&1)!=y for x,y in checks)<=1
 else:valid=False
 return dict(zip(modes,proposal+[v if valid else None for v in proposal])),score,len(log),len(checks)
def trial(seed,kind):
 t,x,s,q,_=example(seed,kind)
 a,score,n,m=decide(x,s,q)
 return t,x,a,score,n,m
if __name__=='__main__':
 with open('test.csv','w') as f:
  out=csv.writer(f);out.writerow(['scenario','id','confidence','calls','checked_calls']+modes)
  for kind in kinds:
   for j in range(384):
    t,shown,a,score,n,m=trial(240000+j,kind)
    out.writerow([kind,j,score,n,m]+['held' if v==None else 'right' if v==t else 'wrong' for v in a.values()])
