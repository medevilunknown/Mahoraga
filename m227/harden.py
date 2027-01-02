from choose import *
from math import comb
def volume(n,left):
 return sum(comb(n,i) for i in range(min(left,n)+1))
def safe(shown,s,ask,mode):
 c={p:0 for p in pool(shown,s)};logs=[]
 while len(c)>1 and len(logs)<6:
  left=5-len(logs)
  def score(x):
   sizes=[sum(volume(left,2-e-int((p>>x&1)!=a)) for p,e in c.items()) for a in [0,1]]
   return max(sizes),sum(x==u for _,u,_ in logs)
  q=[x for x in shown if len({p>>x&1 for p in c})>1]
  if not q:break
  x=min(q,key=score);y=ask(1,x);logs.append((1,x,y))
  c={p:e for p,d in c.items() if (e:=d+int((p>>x&1)!=y))<=2}
 return (next(iter(c)) if len(c)==1 else None),logs
