from isolate import *
def masks():
 return [sum(1<<x for x in range(16) if x&m==z) for a,b in combinations(range(4),2) for m in [(1<<a)|(1<<b)] for z in (0,1<<a,1<<b,m)]
biases=[0]+masks()
def diagnose(shown,s,query):
 mask=sum(1<<x for x in shown)
 if len({p&mask for p in s})<3:return None,[]
 rules={p for a in plausible(shown,s) for p in nearby(a,mask)}
 hypotheses={p:[p^b for b in biases] for p in rules};pool=shown[:];calls=[]
 for j in range(6):
  if len(hypotheses)<=1:break
  def score(x):
   votes=[sum(p>>x&1 for p in values)/len(values) for values in hypotheses.values()]
   # Equal prior weight for each surviving rule. Prefer measurements that separate rules.
   mean=sum(votes)/len(votes)
   return sum((v-mean)**2 for v in votes),mean*(1-mean)
  x=max(pool,key=score);pool.remove(x)
  v=query(0,x);calls.append((0,x,v))
  hypotheses={p:[y for y in ys if (y>>x&1)==v] for p,ys in hypotheses.items()}
  hypotheses={p:ys for p,ys in hypotheses.items() if ys}
 return (next(iter(hypotheses)) if len(hypotheses)==1 else None),calls
def test():
 with open('bias.csv','w') as f:
  o=csv.writer(f);o.writerow('case trial method calls correct wrong defer'.split())
  for kind in ['single','edited','shared','all','collusion','unmodeled']:
   for j in range(256):
    h,t,shown,s,labs=generate(224000+j,'all' if kind=='unmodeled' else kind)
    if kind=='unmodeled':
     # Construct an allowed-looking alternative: one of the competing rules, when possible.
     pool={p for a in plausible(shown,s) for p in nearby(a,sum(1<<x for x in shown)) if p!=t}
     labs=[min(pool) if pool else t^65535]*3
    def query(i,x):
     assert x in shown
     return labs[i]>>x&1
    for name,fn in [('isolate',isolate),('diagnose',diagnose)]:
     v,tr=fn(shown,s,query)
     o.writerow([kind,j,name,len(tr),int(v==t),int(v!=None and v!=t),int(v==None)])
if __name__=='__main__':test()
