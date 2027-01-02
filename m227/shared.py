from study225 import *
def integrate(x,s):
 # Marginalize a common inversion at 0, 1 or 2 positions among 12.
 count=((np.asarray(s)[:,None]>>np.array(x))&1).sum(0)
 d=np.where(bits[:,x]>0,7-count,count)
 a=3.**(-d);b=3.**(d-7)
 z=np.zeros((3,len(R)));z[0]=1
 for i in range(12):
  z[2]=z[2]*a[:,i]+z[1]*b[:,i]
  z[1]=z[1]*a[:,i]+z[0]*b[:,i]
  z[0]*=a[:,i]
 mass=np.array([.65,.1/12,.25/66])@z
 return mass/mass.sum()
def enhanced(seed,kind,methods):
 t,x,s=make(seed,kind)
 p,g,n=prepare(x,s,w)
 mix=p.copy();mix[1]=integrate(x,s)
 out={}
 for m in methods:
  asked=[]
  def ask(j):
   assert j in x and j not in asked and len(asked)<3
   asked.append(j)
   return (t>>j&1)^int(kind=='fault' and len(asked)==1+seed%3)
  if m=='baseline':
   a,tr,sc=solve(x,s,ask,'neural',scores=n);f=0
  else:
   prior=mix if m in ('shared','guard','common') else p
   init={'select':float(g>.5),'specialist':1.,'equal':.5,'common':1.}.get(m,g)
   a,tr,sc=infer(x,prior,init,ask,.15 if m=='guard' else 0)
   f=tr[-1][2]
  out[m]=(a,g,f,sc,len(asked))
 return t,x,out
strategies=['baseline','specialist','select','equal','router','common','shared','guard']
if __name__=='__main__':
 with open('confirm225.csv','w') as f:
  o=csv.writer(f);o.writerow('case id method prior posterior score calls state'.split())
  for kind in ['shift','distorted','new','blend','synchronized','fault','alternate','missing','unanimous']:
   for j in range(256):
    t,x,out=enhanced(400000+j,kind,strategies)
    for m,(a,g,z,sc,cost) in out.items():o.writerow([kind,j,m,g,z,sc,cost,'held' if a==None else 'right' if a==t else 'wrong'])
   f.flush()
