from guard import *
def run_context(name,start,length):
 phases=['new','shift','fault','blend','synchronized','new']*(32//length)
 with open(name+'.csv','w') as f:
  o=csv.writer(f);o.writerow('stream step case stable adaptive guarded local choice previous bucket'.split())
  for s in range(10):
   plan=phases.copy();random.Random(start+s).shuffle(plan)
   global_guard=Guard();guards=[Guard() for _ in range(4)];past=[]
   for j in range(192):
    seed=start+1000*s+j;k=plan[j//length]
    if j>=4:
     b,labels=past[j-4];global_guard.observe(labels);guards[b].observe(labels)
    # Bucket without using scenario identity or true labels.
    t,x,reports=make(seed,k);p,g,n=prepare(x,reports,w)
    log=[]
    def ask(a):
     assert a in x and a not in log
     log.append(a);return (t>>a&1)^int(k=='fault' and len(log)==1+seed%3)
    cand,tr,_=infer(x,p,g,ask)
    mass=p[0].copy()
    for i,y,_ in tr:mass[bits[:,i]!=y]=0
    base=rules[mass.argmax()] if mass.max()>=.90*mass.sum() else None
    # Visible evidence surprise under the initial mixture.
    prob=((1-g)*p[0]+g*p[1])
    for i,y,_ in tr:prob[bits[:,i]!=y]=0
    b=int(g>.5)*2+int(prob.sum()<.04)
    pick=guards[b].current;old=global_guard.current
    scores=label(t,base),label(t,cand);past.append((b,scores))
    o.writerow([s,j,k,*scores,(scores+(0,))[old],(scores+(0,))[pick],pick,old,b])
   f.flush()
if __name__=='__main__':
 run_context('slow2',470000,32);run_context('fast2',485000,4)
