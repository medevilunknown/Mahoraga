import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, random
from itertools import combinations
pairs=list(combinations(range(7),2))
def history(r,group,rate=.04):
 # Past claims on unrelated binary events. The learner never sees past event truth.
 rows=[]
 for _ in range(48):
  y=r.randrange(2);shared=y^(r.random()<.18)
  rows.append([shared^(r.random()<rate) if i in group else y^(r.random()<.13) for i in range(7)])
 return np.array(rows)
def features(rows):
 u=rows-((rows.sum(1)>=4)*1)[:,None]
 d=(rows[:,:,None]!=rows[:,None,:]).mean(0)
 return np.array([[1,d[i,j],np.mean(abs(d[i]-d[j])),d[i].mean()+d[j].mean(),(u[:,i]*u[:,j]).mean()] for i,j in pairs])
def train():
 r=random.Random(22101);X=[];Y=[]
 for _ in range(512):
  g=set(r.sample(range(7),r.choice([0,3,4,5])))
  X.extend(features(history(r,g,r.uniform(.01,.08))))
  Y.extend(int(a in g and b in g) for a,b in pairs)
 X=np.array(X);Y=np.array(Y);w=np.zeros(X.shape[1])
 for _ in range(15):
  p=1/(1+np.exp(-X@w))
  w-=np.linalg.solve(X.T@((p*(1-p))[:,None]*X)+.1*np.eye(len(w)),X.T@(p-Y)+.1*w)
 np.save('source.npy',w)
def groups(rows,w):
 scores=features(rows)@w
 clusters=[{i} for i in range(7)]
 for k in np.argsort(-scores):
  if scores[k]<=0:break
  a,b=pairs[k];A=next(x for x in clusters if a in x);B=next(x for x in clusters if b in x)
  if A!=B and all(scores[pairs.index(tuple(sorted([i,j])))]>0 for i in A for j in B):
   A.update(B);clusters.remove(B)
 return clusters
if __name__=='__main__':train()
