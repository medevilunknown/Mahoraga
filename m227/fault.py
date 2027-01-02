from confirm import *
def tolerant(x,prior,ask,rate):
 # Prior mass for no bad reference, or one at a uniformly selected call index.
 weights=np.array([1-rate]+[rate/3]*3)
 likelihood=np.exp(prior.astype(float)-prior.max())[:,None]*weights[None,:]
 left=x.copy()
 for k in range(3):
  mass=likelihood.sum(1)
  flip=likelihood[:,k+1]
  prob=((mass-2*flip)@bits+flip.sum())/mass.sum()
  j=min(left,key=lambda i:abs(prob[i]-.5));left.remove(j)
  y=ask(j)
  likelihood*=((bits[:,j,None]!=y)==(np.arange(4)[None,:]==k+1))
 mass=likelihood.sum(1)
 best=mass.argmax()
 return rules[best] if mass[best]>=.90*mass.sum() else None
if __name__=='__main__':
 with open('fault.csv','w') as f:
  o=csv.writer(f);o.writerow('kind id in_pool method calls score state'.split())
  for cond in ['shift','distorted','new','alternate','missing']:
   for j in range(256):
    t,x,s=world(370000+j,cond)
    inside=int(t in pool(x,s))
    prior=np.maximum(0,features(x,s)@A+B)@C
    for bad in [False,True]:
     for name,rate in [('strict',0),('low',.1),('balanced',.5)]:
      queries=[]
      def ask(i):
       assert i in x and i not in queries
       queries.append(i)
       return (t>>i&1)^int(bad and len(queries)==j%3+1)
      p=solve(x,s,ask,'neural',scores=prior)[0] if not rate else tolerant(x,prior,ask,rate)
      assert len(queries)==3
      o.writerow([cond+('_bad' if bad else ''),j,inside,name,3,'','held' if p==None else 'right' if p==t else 'wrong'])
   f.flush()
