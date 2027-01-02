from confirm import *
from collections import Counter
def describe(x,s):
 # Seven anonymous publishers. Only shown bits enter the router.
 a=((np.array(s)[:,None]>>np.array(x))&1).astype(float)
 d=np.sort((a[:,None]!=a[None,:]).mean(2)[np.triu_indices(7,1)])
 counts=np.minimum(a.sum(0),7-a.sum(0))
 return np.array([1,d.mean(),d.std(),d[0],d[4],d[9],d[-1],*(np.mean(counts==i) for i in range(4))])
def train():
 X=[];Y=[]
 for j in range(1800):
  kind=['clean','shift','distorted','new','new','new'][j%6]
  _,x,s=world(380000+j,kind)
  X.append(describe(x,s));Y.append(kind=='new')
 X=np.stack(X);Y=np.array(Y)
 w=np.zeros(X.shape[1])
 for i in range(16):
  p=1/(1+np.exp(-X@w))
  w-=np.linalg.solve(X.T@((p*(1-p))[:,None]*X)+.06*np.eye(len(w)),X.T@(p-Y)+.06*w)
 np.save('router.npy',w.astype('f'))
def prepare(x,s,w):
 gate=1/(1+np.exp(-describe(x,s)@w))
 f=features(x,s)
 n=np.maximum(0,f@A+B)@C
 # Independent flips at nominal probability 1/4.
 iid=-np.log(3)*f[:,:7].sum(1)
 z=np.stack([n,iid]).astype(float)
 z=np.exp(z-z.max(1,keepdims=True))
 return z/z.sum(1,keepdims=True),np.clip(gate,.02,.98),n
def infer(x,prior,gate,ask,rate=0):
 p=prior*np.array([1-gate,gate])[:,None]
 # Model a single possible wrong check as four latent cases, including no fault.
 weights=np.array([1-rate,rate/3,rate/3,rate/3])
 h=p[:,:,None]*weights[None,None,:]
 left=x.copy();trace=[]
 for k in range(3):
  sums=h.sum((0,2))
  flip=h[:,:,k+1].sum(0)
  prob=((sums-2*flip)@bits+flip.sum())/sums.sum()
  j=min(left,key=lambda i:abs(prob[i]-.5))
  left.remove(j)
  y=ask(j)
  h*=((bits[:,j,None]!=y)==(np.arange(4)[None,:]==k+1))[None,:,:]
  trace.append((j,y,h[1].sum()/h.sum()))
 mass=h.sum((0,2))
 score=mass.max()/mass.sum()
 return (rules[mass.argmax()] if score>=.90 else None),trace,score
if __name__=='__main__':train()
