from rank import *
W=np.load('rank.npy')
def world(seed,kind):
 t,x,s,_,_=setup(seed,kind if kind in ('distorted','shift','alternate') else 'useful')
 rng=random.Random(197+seed)
 if kind=='new':
  # Unequal independent noise. No synchronized flip.
  s=[t^sum(1<<j for j in rng.sample(x,rng.randint(1,5))) for i in range(7)]
 if kind=='missing':
  t=rng.choice([int(p) for p in range(0,65536,97) if p not in forms])
  s=[t^sum(1<<j for j in rng.sample(x,rng.randint(1,3))) for i in range(7)]
 return t,x,s
def solve(x,s,ask,mode,threshold=.90,scores=None):
 prior=features(x,s)@W if scores is None else scores
 permitted=set(pool(x,s))
 old=np.array([p in permitted for p in rules])
 alive=np.ones(len(R),bool);log=[]
 for k in range(3):
  use_old=mode in ('fixed','reopen') and np.any(old&alive)
  if mode=='fixed' and not use_old:break
  active=alive&old if use_old else alive
  if use_old and active.sum()==1 and mode=='fixed':break
  if use_old and active.sum()==1:
   # Challenge the provisional winner against the best surviving rival.
   use_old=False;active=alive
  u=active.astype(float) if use_old else np.exp(prior.astype(float)-prior[active].max())*active
  u/=u.sum()
  left=[j for j in x if j not in dict(log)]
  prob=u@bits
  j=min(left,key=lambda i:abs(prob[i]-.5))
  if mode=="challenge" and k==2:
   j=max(left,key=lambda i:abs(prob[i]-.5))
  elif abs(prob[j]-.5)>.49999999:
   if mode=='fixed':break
   # Probe a consensus point if no informative split remains.
   j=min(left,key=lambda i:abs(bits[alive,i].mean()-.5))
  y=ask(j);log.append((j,y));alive&=(bits[:,j]==y)
  if not alive.any():break
 kept=old&alive
 if mode=='fixed' or (mode=='reopen' and kept.any()):
  return (rules[np.flatnonzero(kept)[0]] if kept.sum()==1 else None),log,0
 if not alive.any():return None,log,0
 best=int(np.argmax(np.where(alive,prior,-np.inf)))
 score=1/np.exp(prior[alive]-prior[best]).sum()
 return (rules[best] if score>=threshold else None),log,score
def trial(seed,kind,modes=('fixed','reopen','rank')):
 t,x,s=world(seed,kind)
 outcomes={}
 for m in modes:
  def ask(j):
   assert j in x
   return t>>j&1
  outcomes[m]=solve(x,s,ask,m)
 return t,x,s,outcomes
if __name__=='__main__':
 with open('pilot.csv','w') as f:
  o=csv.writer(f);o.writerow('kind id in_pool method calls score state'.split())
  for kind in ['clean','shift','distorted','new','alternate','missing']:
   for j in range(256):
    t,x,s,results=trial(330000+j,kind)
    for m,(p,log,a) in results.items():o.writerow([kind,j,int(t in pool(x,s)),m,len(log),a,'held' if p==None else 'right' if p==t else 'wrong'])
