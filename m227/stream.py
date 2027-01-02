from study225 import *
from collections import deque
def predict(seed,kind):
 t,x,s=make(seed,kind)
 z,g,n=prepare(x,s,w)
 def oracle(i):return (t>>i&1)^int(kind=='fault' and len(log)==1+seed%3)
 def ask(i):
  assert i in x and i not in log and len(log)<3
  log.append(i);return oracle(i)
 log=[]
 candidate,tr,_=infer(x,z,g,ask)
 assert len(log)==3
 # Score the stable strategy with exactly the same answers.
 mass=z[0].copy()
 for j,y,_ in tr:mass[bits[:,j]!=y]=0
 stable=rules[mass.argmax()] if mass.max()>=.90*mass.sum() else None
 return t,stable,candidate
def label(t,p):return 0 if p is None else 1 if t==p else -1
def utility(y):return y if y>=0 else -3
class Controller:
 def __init__(self,window=12,threshold=5):
  self.history=deque(maxlen=window);self.current=0;self.threshold=threshold
 def observe(self,left,right):
  self.history.append(utility(right)-utility(left))
  before=self.current
  if sum(self.history)>=self.threshold:self.current=1
  if sum(self.history)<=-self.threshold:self.current=0
  return self.current-before
def run(name,start,streams,length,phases,delay=4):
 with open(name+'.csv','w') as f:
  o=csv.writer(f);o.writerow('stream step case stable adaptive served choice switch'.split())
  for s in range(streams):
   c=Controller();past=[];plan=phases.copy()
   if s%2:plan.reverse()
   for j in range(length*len(plan)):
    k=plan[j//length];transition=0
    if j>=delay:transition=c.observe(*past[j-delay])
    pick=c.current
    t,a,b=predict(start+1000*s+j,k)
    scores=label(t,a),label(t,b);past.append(scores)
    o.writerow([s,j,k,*scores,scores[pick],pick,transition])
   f.flush()
if __name__=='__main__':
 run('pilot',430000,4,32,['new','synchronized','new','shift','fault','new'])
