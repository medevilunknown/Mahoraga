from stream import *
import json
class Guard:
 # Choices 0 stable, 1 adaptive, 2 hold all.
 def __init__(self):
  self.current=1;self.history=deque(maxlen=10)
 def observe(self,labels):
  self.history.append(labels)
  totals=[sum(utility(pair[i]) for pair in self.history) for i in range(2)]+[0]
  best=max([1,0,2],key=lambda i:totals[i])
  old=self.current
  if totals[best]-totals[old]>=3:self.current=best
  return old,self.current
 def save(self):return json.dumps([self.current,list(self.history)],separators=(',',':'))
 @classmethod
 def restore(cls,s):
  i,h=json.loads(s)
  if i not in (0,1,2) or len(h)>10 or any(len(p)!=2 or any(v not in (-1,0,1) for v in p) for p in h):raise ValueError()
  c=cls();c.current=i;c.history.extend(h);return c
def simulate(name,start,length,streams,phases):
 with open(name+'.csv','w') as f:
  o=csv.writer(f);o.writerow('stream step case stable adaptive original guarded choice previous'.split())
  for s in range(streams):
   plan=phases.copy();random.Random(start+s).shuffle(plan)
   g=Guard();c=Controller();past=[]
   for j in range(len(plan)*length):
    k=plan[j//length];old=g.current
    if j>=4:g.observe(past[j-4]);c.observe(*past[j-4])
    if j%31==30:
     snapshot=g.save();g=Guard.restore(snapshot);assert g.save()==snapshot
    pick=g.current
    t,a,b=predict(start+1000*s+j,k)
    labels=label(t,a),label(t,b);past.append(labels)
    o.writerow([s,j,k,*labels,labels[c.current],(labels+(0,))[pick],pick,old])
   f.flush()
if __name__=='__main__':
 simulate('slow',440000,32,10,['new','shift','fault','blend','synchronized','new'])
 simulate('fast',455000,4,10,['new','shift','fault','blend','synchronized','new']*8)
