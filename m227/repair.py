from test import *
from functools import lru_cache
def plausible(shown,signals):
 # Distinct majority tables for any three reports. Equality outside shown must not matter.
 mask=sum(1<<x for x in shown)
 return {(a&b|a&c|b&c)&mask for a,b,c in combinations(signals,3)}
@lru_cache(maxsize=32768)
def nearby(z,mask):
 return tuple(p for p in forms if ((p^z)&mask).bit_count()<=1)
def repair(hist,shown,signals,query,policy='adaptive',budget=6):
 mask=sum(1<<x for x in shown)
 z=claim(shown,signals,groups(hist,W))
 alts=plausible(shown,signals)
 c=sorted({p for a in alts for p in nearby(a,mask)})
 pool=shown[:];calls=[];checked={}
 def score(x):
  n=sum((p>>x)&1 for p in c)
  return n*(len(c)-n),sum(((p^z)>>x)&1 for p in c)
 while c and pool:
  remaining=budget-len(calls)
  if remaining<(3 if policy=='triple' else 2 if policy=='adaptive' else 1):break
  if len(c)==1 and not any((c[0]^z)>>x&1 for x in pool):break
  x=max(pool,key=score);pool.remove(x)
  def ask(i):
   y=query(i,x);calls.append((i,x,y));return y
  y=ask(0)
  if policy!='single':
   b=ask(1)
   if y!=b:
    if remaining<3:break
    y=ask(2)
   elif policy=='triple':ask(2)
  checked[x]=y
  c=[p for p in c if (p>>x)&1==y]
 return (c[0] if len(c)==1 and not any((c[0]^z)>>x&1 for x in shown if x not in checked) else None),calls
def generate(seed,kind):
 hist,g,t,shown,signals,labs=scene(seed,'single' if kind in ('edited','collusion') else kind)
 if kind=='edited':
  r=random.Random(seed*3)
  for i in sorted(g):
   signals[i]^=1<<r.choice(shown)
 if kind=='collusion':
  # All seven channels are duplicates. There is no independent trio.
  signals=[signals[min(g)]]*7
 return hist,t,shown,signals,labs
def run():
 with open('confirm.csv','w') as f:
  o=csv.writer(f);o.writerow('kind seed policy calls correct wrong defer'.split())
  for kind in ['single','drift','quiet','edited','independent','shared','all','collusion']:
   for j in range(256):
    h,t,shown,s,labs=generate(221900+j,kind)
    def check(i,x):
     assert x in shown
     return (labs[i]>>x)&1
    for m in ['history','exact','single','triple','adaptive']:
     if m in ('history','exact'):
      if m=='history':cs=groups(h,W)
      else:
       shape=sum(1<<x for x in shown);sets={}
       for i,v in enumerate(s):sets.setdefault(v&shape,set()).add(i)
       cs=list(sets.values())
      a,calls,_=solve(shown,s,cs,check,'adaptive')
     else:a,calls=repair(h,shown,s,check,m)
     assert len(calls)<=6
     o.writerow([kind,j,m,len(calls),int(a==t),int(a!=None and a!=t),int(a==None)])
if __name__=='__main__':run()
