from bias import diagnose,generate,plausible,nearby,forms
import random,csv
def pool(shown,s):
 mask=sum(1<<x for x in shown)
 if len(set(x&mask for x in s))<3:return []
 return sorted({p for a in plausible(shown,s) for p in nearby(a,mask)})
def choose(shown,s,ask,mode):
 if mode=='old':return diagnose(shown,s,ask)
 c={p:0 for p in pool(shown,s)}
 log=[];hint=None
 def test(i,x):
  assert len(log)<6 and x in shown
  val=ask(i,x);log.append((i,x,val));return val
 if mode=='mixed' and len(c)>1:
  x=min(shown,key=lambda x:abs(sum(1-2*(p>>x&1) for p in c)))
  hint=x,test(0,x)
 while len(c)>1 and len(log)<6:
  rem=6-len(log)
  def score(x):
   # A clean hypothesis can survive one future disagreement.
   sides=[0,0];tie=[0,0]
   for p,e in c.items():
    y=p>>x&1
    sides[y]+=rem if not e else 1
    if not e:sides[1-y]+=1
    if hint and (p>>hint[0]&1)==hint[1]:tie[y]+=1
   return max(sides),max(tie),sum(u==x for _,u,_ in log)
  x=min(shown,key=score)
  if len({p>>x&1 for p in c})==1:
   left=[x for x in shown if len({p>>x&1 for p in c})>1]
   if not left:break
   x=min(left,key=score)
  if mode=='repeat':
   if rem<2:break
   a,b=test(1,x),test(1,x)
   if a!=b:
    if rem<3:break
    a=test(1,x)
   c={p:0 for p in c if (p>>x&1)==a}
  else:
   y=test(1,x)
   c={p:e for p,d in c.items() if (e:=d+int(y!=(p>>x&1)))<=1}
 return (next(iter(c)) if len(c)==1 else None),log
def case(seed,kind):
 _,t,shown,s,labs=generate(seed,'edited' if kind=='edited' else 'all')
 # Primary verifier has a recurring bias. The auxiliary measurement has separate errors.
 rng=random.Random(22100000+seed)
 bad=rng.randrange(6)
 alt=rng.choice([j for j in range(6) if j!=bad])
 if kind=='novel':
  # Flip an arbitrary set of five inputs rather than four settings defined by two flags.
  labs[0]=t^sum(1<<x for x in rng.sample(shown,5))
 def run(mode):
  idx=0
  def ask(i,x):
   nonlocal idx
   assert x in shown
   if i==0 or kind=='linked':return labs[0]>>x&1
   flip=idx==bad or (kind=='two' and idx==alt)
   idx+=1
   return (t>>x&1)^int(flip)
  if mode=="safe":
   from harden import safe
   return safe(shown,s,ask,mode)
  a,log=choose(shown,s,ask,mode)
  return a,log
 return t,shown,s,run
if __name__=='__main__':
 with open('decisions.csv','w') as f:
  o=csv.writer(f);o.writerow('kind id mode cost correct wrong withheld'.split())
  for kind in ['base','novel','edited','two','linked']:
   for j in range(384):
    t,x,s,run=case(225000+j,kind)
    for mode in ['old','mixed','repeat','adaptive']:
     a,log=run(mode)
     o.writerow([kind,j,mode,len(log),int(a==t),int(a!=None and a!=t),int(a==None)])
