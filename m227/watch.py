"""Measure whether to release a proposed 16-state rule. No target labels at inference."""
from choose import choose,pool,generate
import numpy as np,random,csv
def example(seed,kind):
 _,t,shown,s,_=generate(seed,'all')
 r=random.Random(seed+17317)
 primary=t^sum(1<<x for x in r.sample(shown,5))
 bad=r.randrange(6)
 change=r.randrange(1,5)
 tweak=r.choice(shown)
 if kind=='shift':
  # Change the seven-source error process as well as the checker.
  s=[p^(1<<r.choice(shown)) for p in s]
 if kind=='mimic':
  alternatives=[p for p in pool(shown,s) if p!=t]
  primary=min(alternatives,key=lambda p:((p^t)&sum(1<<x for x in shown)).bit_count()) if alternatives else primary
 def query(i,x):
  assert x in shown and 0<=i<6
  if kind in ('copy','mimic') or (kind in ('drift','shift') and i>=change):return primary>>x&1
  if kind=='edited':return (primary>>x&1)^int(x==tweak)
  return (t>>x&1)^int(i==bad)
 return t,shown,s,query,primary
def propose(shown,s,query):
 def ask(i,x):
  assert i==1
  v=query(len(log),x);log.append((x,v));return v
 log=[]
 p,_=choose(shown,s,ask,'adaptive')
 return p,log
def features(shown,s,p,log):
 # Ignore all report bits outside the twelve published settings.
 mask=sum(1<<x for x in shown)
 d=sorted(((q^p)&mask).bit_count()/12 for q in s)
 errors=[int((p>>x&1)!=y) for x,y in log]
 conflict=sum(any(x==u and y!=v for u,v in log[:j]) for j,(x,y) in enumerate(log))
 def disagree(x,y):return sum((u>>x&1)!=y for u in s)/7
 a=[disagree(x,y) for x,y in log]
 b=[disagree(x,p>>x&1) for x in shown]
 return np.array([1,len(log)/6,len(set(x for x,y in log))/6,conflict,sum(errors),
  sum(errors[-2:]),sum(a)/6,sum(b)/12,sum(i*i for i in b)/12,min(d),max(d),
  sum(d)/7,d[2],d[4],len(pool(shown,s))/25,sum(v==1 for v in b)/12])
def fit():
 X=[];y=[]
 for i in range(3000):
  t,shown,s,q,_=example(230000+i,['useful','copy','drift'][i%3])
  p,log=propose(shown,s,q)
  if p is not None:X.append(features(shown,s,p,log));y.append(int(p==t))
 x=np.stack(X);y=np.array(y);w=np.zeros(x.shape[1])
 for _ in range(20):
  a=1/(1+np.exp(-(x@w)))
  w-=np.linalg.solve(x.T@((a*(1-a))[:,None]*x)+.15*np.eye(len(w)),x.T@(a-y)+.15*w)
 print('train',len(y),sum(y),w)
 np.save('gate.npy',w)
def predict(w,shown,s,q):
 p,log=propose(shown,s,q)
 if p is None:return p,log,0
 return p,log,float(1/(1+np.exp(-features(shown,s,p,log)@w)))
if __name__=='__main__':fit()
