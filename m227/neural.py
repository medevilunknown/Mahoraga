from rank import *
def fit():
 rng=np.random.default_rng(2241)
 X=[];Y=[]
 for j in range(1200):
  t,x,s,*_=setup(340000+j,['useful','shift','distorted'][j%3])
  X.append(features(x,s));Y.append(rules.index(t))
 X=np.stack(X);Y=np.array(Y)
 P=[rng.normal(0,.14,(28,24)).astype('f'),np.zeros(24,'f'),rng.normal(0,.14,24).astype('f')]
 m=[0]*3;v=[0]*3
 for step in range(1,1301):
  idx=rng.choice(len(X),12,replace=False)
  a=X[idx].reshape(-1,28)
  h=np.maximum(0,a@P[0]+P[1]);z=(h@P[2]).reshape(12,-1)
  p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True)
  ix=np.arange(12),Y[idx]
  if step%200==0:print(step,-np.log(p[ix]+1e-12).mean(),flush=True)
  p[ix]-=1;d=p.ravel()/12
  dh=d[:,None]*P[2]*(h>0)
  for i,g in enumerate([a.T@dh,dh.sum(0),h.T@d]):
   g+=.0003*P[i]
   m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
   P[i]-=.007*m[i]/(1-.9**step)/(np.sqrt(v[i]/(1-.999**step))+1e-7)
 np.savez('neural.npz',*P)
if __name__=='__main__':fit()
