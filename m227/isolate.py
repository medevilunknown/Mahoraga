from repair import *
def isolate(shown,signals,query,budget=6):
 mask=sum(1<<x for x in shown)
 choices=plausible(shown,signals)
 c=sorted({p for a in choices for p in nearby(a,mask)})
 pool=shown[:];calls=[];trusted=None
 def score(x):
  n=sum((p>>x)&1 for p in c)
  return n*(len(c)-n)
 while len(c)>1 and pool:
  if budget-len(calls)<(1 if trusted!=None else 2):break
  x=max(pool,key=score)
  if score(x)==0:break
  pool.remove(x)
  def ask(i):
   y=query(i,x);calls.append((i,x,y));return y
  if trusted!=None:y=ask(trusted)
  else:
   y=ask(0);b=ask(1)
   if y!=b:
    if len(calls)==budget:break
    y=ask(2);trusted=2
  c=[p for p in c if (p>>x)&1==y]
 return (c[0] if len(c)==1 else None),calls
def run():
 with open('final.csv','w') as f:
  o=csv.writer(f);o.writerow('kind seed policy calls correct wrong defer'.split())
  for kind in ['single','drift','quiet','edited','independent','shared','all','collusion']:
   for j in range(256):
    h,t,shown,s,labs=generate(222300+j,kind)
    def check(i,x):
     assert x in shown
     return (labs[i]>>x)&1
    for m in ['history','exact','adaptive','isolate']:
     if m in ('history','exact'):
      if m=='history':cs=groups(h,W)
      else:
       shape=sum(1<<x for x in shown);sets={}
       for i,v in enumerate(s):sets.setdefault(v&shape,set()).add(i)
       cs=list(sets.values())
      a,calls,_=solve(shown,s,cs,check,'adaptive')
     elif m=='adaptive':a,calls=repair(h,shown,s,check)
     else:a,calls=isolate(shown,s,check)
     assert len(calls)<=6
     o.writerow([kind,j,m,len(calls),int(a==t),int(a!=None and a!=t),int(a==None)])
if __name__=='__main__':run()
