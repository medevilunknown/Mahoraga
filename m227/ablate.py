from shared import *
def unchanged(prior,g,tr):
 c=prior.copy()
 for j,y,_ in tr:c[:,bits[:,j]!=y]=0
 c/=c.sum(1,keepdims=True)
 m=(1-g)*c[0]+g*c[1]
 return rules[m.argmax()] if m.max()>=.9 else None
def status(a,t):return 'held' if a is None else 'right' if a==t else 'wrong'
with open('ablation.csv','w') as f:
 o=csv.writer(f);o.writerow('kind id before after changed'.split())
 for kind in ['shift','new','blend','synchronized','distorted','fault']:
  for j in range(256):
   seed=420000+j;t,x,s=make(seed,kind)
   prior,g,n=prepare(x,s,w);idx=[]
   def ask(i):
    idx.append(i);return (t>>i&1)^int(kind=='fault' and len(idx)==1+seed%3)
   a,tr,sc=infer(x,prior,g,ask)
   b=unchanged(prior,g,tr)
   o.writerow([kind,j,status(b,t),status(a,t),int((g>.5)!=(tr[-1][-1]>.5))])
