from sources import *
from learn220 import forms, MASK
import csv
W=np.load('source.npy')
def scene(seed,case):
 r=random.Random(seed);g=set(r.sample(range(7),5))
 hist=history(r,g if case!='independent' else set())
 if case=='drift':g=set(r.sample(range(7),5))
 if case=='independent':g=set()
 if case=='quiet':hist=history(r,g,.18)
 p=r.choice(list(forms)[2:]);order=r.sample(range(16),16)
 shown=order[:12]
 glitch=r.choice(shown);bad=1<<glitch
 noise=r.sample([x for x in shown if x!=glitch],7)
 root=bad|(1<<noise[0])|(1<<noise[1])
 signals=[(p^(root if i in g else bad^(1<<noise.pop()))) for i in range(7)]
 # Fault recurs on every setting with a particular pair of flag values.
 a,b=r.sample(range(4),2);m=(1<<a)|(1<<b)
 bias=sum(1<<x for x in range(16) if x&m==glitch&m)
 labs=[p^bias,p,p]
 if case=='shared':labs[1]^=bias
 if case=='all':labs[1]^=bias;labs[2]^=bias
 if case=='clean':labs[0]=p
 r.shuffle(labs)
 return hist,g,p,shown,signals,labs
def claim(shown,signals,clusters):
 z=0
 for x in shown:
  votes=[sum(2*((signals[i]>>x)&1)-1 for i in cluster) for cluster in clusters]
  n=sum(int(k>0)-int(k<0) for k in votes)
  z|=int(n>0 or (n==0 and sum(votes)>0))<<x
 return z
def solve(shown,signals,clusters,query,policy,budget=6):
 z=claim(shown,signals,clusters);mask=sum(1<<x for x in shown)
 c=[p for p in forms if ((p^z)&mask).bit_count()<=1]
 pool=shown[:];log=[];checked={}
 def score(x):
  n=sum((p>>x)&1 for p in c)
  return n*(len(c)-n),sum(((p^z)>>x)&1 for p in c)
 while c and pool:
  remaining=budget-len(log)
  if remaining<(3 if policy=='triple' else 2 if policy=='adaptive' else 1):break
  x=max(pool,key=score);pool.remove(x)
  def ask(i):
   y=query(i,x);log.append((i,x,y));return y
  y=ask(0)
  if policy in ('adaptive','triple'):
   v=ask(1)
   if y!=v:
    if remaining<3:break
    y=ask(2)
   elif policy=='triple':ask(2)
  checked[x]=y
  c=[p for p in c if (p>>x)&1==y]
  if len(c)==1 and all((c[0]^z)>>i&1==0 or i in checked for i in shown):break
 ok=len(c)==1 and all((c[0]^z)>>i&1==0 or i in checked for i in shown)
 return c[0] if ok else None,log,z
def run():
 with open('raw.csv','w') as f:
  o=csv.writer(f);o.writerow('case seed grouping policy tp fp fn claim_errors calls accepted wrong'.split())
  for case in ('clean','single','quiet','independent','drift','shared','all'):
   for j in range(384):
    hist,g,p,shown,signals,labs=scene(221500+j,case)
    mask=sum(1<<x for x in shown)
    def check(i,x):
     assert x in shown
     return (labs[i]>>x)&1
    for kind,cs in [('raw',[{i} for i in range(7)]),('learned',groups(hist,W)),('oracle',([g] if g else [])+[{i} for i in range(7) if i not in g])]:
     pred={tuple(sorted(pair)) for a in cs for pair in combinations(a,2)}
     gold=set(combinations(sorted(g),2))
     for method in ('single','triple','adaptive'):
      ans,log,z=solve(shown,signals,cs,check,method)
      o.writerow([case,j,kind,method,len(pred&gold),len(pred-gold),len(gold-pred),((z^p)&mask).bit_count(),len(log),int(ans!=None),int(ans!=None and ans!=p)])
if __name__=='__main__':run()
