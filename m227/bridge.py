import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from corpus import *
D,T,V,L,A,K=48,48,len(vocab),2,3,16
WIDTHS=(64,128)
def init(seed):
 r=np.random.default_rng(seed)
 def mat(m,n,s):return (r.standard_normal((m,n))*s).astype('f')
 P=[mat(V,D,.12),mat(T,D,.04)]
 for _ in range(L):P.extend([mat(D,D*3,.12),mat(D,D,.045),mat(D,128,.10),mat(128,D,.032)])
 return P+[mat(D,V,.08)]
def trim(P,w):
 return [a[:,:w].copy() if i in (4,8) else a[:w].copy() if i in (5,9) else a.copy() for i,a in enumerate(P)]
def norm(x):
 r=1/np.sqrt((x*x).mean(-1,keepdims=True)+1e-5)
 return x*r,r
def back(g,x,r):return (g-x*(x*g).mean(-1,keepdims=True))*r
def soft(x):
 e=np.exp(x-x.max(-1,keepdims=True))
 return e/e.sum(-1,keepdims=True)
mask=np.triu(np.full((T,T),-1e9,'f'),1)
def run(P,x,w,y=None,bias=None,layout=0,turn=None,mem=None):
 b,l=x.shape
 E,pos=P[:2];Z=P[-1]
 def heads(a):return a.reshape(b,l,A,K).transpose(0,2,1,3)
 def flat(a):return a.transpose(0,2,1,3).reshape(b*l,D)
 def tr(i):return i.swapaxes(-1,-2)
 idx0=np.arange(l)
 if layout:
  boundary=(x==ids['.'])|(x==ids['?'])
  if turn is not None:boundary[np.arange(b),turn-1]=True
  starts=np.pad(boundary[:,:-1],((0,0),(1,0)))
  offset=np.maximum.accumulate(starts*idx0,axis=1)
  if layout&1:bias=(offset[:,:,None]!=offset[:,None,:])[:,None].astype('f')*(-1e9)
 position=idx0-offset if layout&2 else idx0
 R=(E[x]+pos[position]).reshape(-1,D)
 if mem is not None:R.reshape(b,l,D)[:,:4]=mem+pos[:4]
 cache=[]
 for j in range(L):
  U,O,F,H=P[2+4*j:6+4*j]
  a,ar=norm(R)
  q,k,v=map(heads,np.split(a@U,3,-1))
  s=soft((q@tr(k))*(K**-.5)+mask[:l,:l]+(bias if bias is not None and j==0 else 0))
  m=flat(s@v)
  u=R+m@O;n,nr=norm(u)
  h=np.maximum(0,n@F[:,:w])
  R=u+h@H[:w]
  cache.append((a,ar,q,k,v,s,m,n,nr,h))
 t,rt=norm(R)
 idx,label=y
 feats=t[idx]
 if isinstance(label,str) and label=="readout":return feats
 p=soft(feats@Z)
 if label is None:return p
 loss=-np.log(p[np.arange(len(idx)),label]+1e-20).mean()
 p[np.arange(len(idx)),label]-=1;p/=len(idx)
 G=[None]*len(P);G[-1]=feats.T@p
 g=np.zeros_like(t);g[idx]=p@Z.T
 z=back(g,t,rt)
 for j in reversed(range(L)):
  U,O,F,H=P[2+4*j:6+4*j]
  a,ar,q,k,v,s,m,n,nr,h=cache[j]
  dH=np.zeros_like(H);dH[:w]=h.T@z
  dh=(z@H[:w].T)*(h>0)
  dF=np.zeros_like(F);dF[:,:w]=n.T@dh
  du=z+back(dh@F[:,:w].T,n,nr)
  dm=heads(du@O.T);ds=dm@tr(v)
  da=s*(ds-(ds*s).sum(-1,keepdims=True))*(K**-.5)
  dqkv=np.concatenate([flat(da@k),flat(tr(da)@q),flat(tr(s)@dm)],-1)
  G[2+4*j:6+4*j]=[a.T@dqkv,m.T@du,dF,dH]
  z=du+back(dqkv@U.T,a,ar)
 if mem is not None:return loss,z.reshape(b,l,D)[:,:4]
 G[0]=np.zeros_like(E);np.add.at(G[0],x,z.reshape(b,l,D))
 G[1]=np.zeros_like(pos)
 if layout&2:np.add.at(G[1],position,z.reshape(b,l,D))
 else:G[1][:l]=z.reshape(b,l,D).sum(0)
 return loss,G
def load(name):
 with np.load(name+'.npz') as s:return [s[k] for k in s.files]
