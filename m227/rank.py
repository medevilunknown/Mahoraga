import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from revise import setup,forms,pool
import numpy as np,random,csv
rules=list(forms)
R=np.array(rules,dtype=np.uint16)
bits=((R[:,None]>>np.arange(16))&1).astype('f')
def features(x,s):
 # Only the visible 12 positions. Source order has no meaning.
 inputs=np.asarray(s,dtype=np.uint16)
 mask=sum(1<<j for j in x)
 d=np.bitwise_count((R[:,None]^inputs)&mask).astype(int)
 hist=np.stack([(d==k).sum(1) for k in range(13)],axis=1)
 count=((inputs[:,None]>>np.array(x))&1).sum(0)
 e=np.where(bits[:,x]>0,7-count,count)
 patterns=np.stack([(e==k).sum(1) for k in range(8)],axis=1)
 return np.hstack([np.sort(d,axis=1),hist,patterns]).astype('f')
def train():
 fs=[];y=[]
 for j in range(768):
  t,x,s,*_=setup(320000+j,['useful','shift','distorted'][j%3])
  fs.append(features(x,s));y.append(rules.index(t))
 X=np.stack(fs);del fs
 w=np.zeros(X.shape[-1],'f');m=v=0
 rng=np.random.default_rng(224)
 for step in range(1,501):
  ids=rng.choice(len(y),32,replace=False)
  batch=X[ids].reshape(-1,w.size)
  z=(batch@w).reshape(32,-1)
  z-=z.max(1,keepdims=True)
  p=np.exp(z);p/=p.sum(1,keepdims=True)
  ix=(np.arange(32),np.asarray(y)[ids])
  if step%100==0:print(step,-np.log(p[ix]+1e-12).mean(),flush=True)
  p[ix]-=1
  grad=batch.T@p.ravel()/32+.001*w
  m=.9*m+.1*grad;v=.999*v+.001*grad**2
  w-=.04*(m/(1-.9**step))/(np.sqrt(v/(1-.999**step))+1e-7)
 np.save('rank.npy',w)
if __name__=='__main__':train()
