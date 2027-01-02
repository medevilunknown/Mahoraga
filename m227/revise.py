from choose import forms
from evaluate import *
def extra(shown,s,p,log):
 # Agreement profile of each distinct report against the proposed answer.
 mask=sum(1<<x for x in shown)
 roots=set(a&mask for a in s)
 ds=[((a^p)&mask).bit_count() for a in roots]
 hist=[sum(sum((a^p)>>x&1 for a in roots)==n for x in shown)/12 for n in range(8)]
 return np.r_[features(shown,s,p,log),[ds.count(i)/len(ds) for i in range(13)],hist,len(ds),sum(d>4 for d in ds)]
def learn():
 X=[];Y=[]
 for j in range(4200):
  t,shown,s,q,_=example(250000+j,kinds[j%6])
  p,log=propose(shown,s,q)
  if p!=None:X.append(extra(shown,s,p,log));Y.append(int(t==p))
 X=np.stack(X);Y=np.array(Y);v=np.zeros(X.shape[1])
 for _ in range(18):
  prob=1/(1+np.exp(-X@v))
  v-=np.linalg.solve(X.T@((prob*(1-prob))[:,None]*X)+.07*np.eye(len(v)),X.T@(prob-Y)+.07*v)
 print('train',len(Y),sum(Y));np.save('revised.npy',v)
def setup(seed,kind):
 if kind in kinds:return example(seed,kind)
 # New conditions: all sources faithfully describe the same alternative world,
 # or report publishers introduce between zero and two additional edits.
 t,shown,s,q,primary=example(seed,'useful')
 r=random.Random(seed+8271)
 if kind=='distorted':
  s=[a^sum(1<<x for x in r.sample(shown,r.randrange(3))) for a in s]
  return t,shown,s,q,primary
 if kind=='alternate':
  hidden=r.choice([p for p in forms if p!=t])
  return hidden,shown,s,q,primary
 raise ValueError(kind)
def classify(v,seed,kind):
 t,shown,s,q,_=setup(seed,kind)
 p,log,score=predict(W,shown,s,q)
 probs=0 if p is None else float(1/(1+np.exp(-extra(shown,s,p,log)@v)))
 return t,shown,p,score,probs,len(log)
if __name__=='__main__':learn()
