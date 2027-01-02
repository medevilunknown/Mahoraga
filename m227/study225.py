from router import *
w=np.load('router.npy')
modes=['baseline','specialist','equal','select','router','tolerant']
def make(seed,kind):
 t,x,s=world(seed,kind if kind in ['shift','distorted','new','alternate','missing'] else 'new')
 rng=random.Random(225+seed)
 if kind=='blend':
  # Hold out intermediate copy counts. Randomly ordered, with occasional edits.
  for i in range(1,rng.randint(2,5)):
   s[i]=s[0]^(1<<rng.choice(x) if rng.random()<.4 else 0)
  rng.shuffle(s)
 if kind=='synchronized':
  mask=sum(1<<i for i in rng.sample(x,2))
  s=[u^mask for u in s]
 if kind=='unanimous':
  mask=sum(1<<i for i in rng.sample(x,2))
  s=[t^mask]*7
 return t,x,s
def episode(seed,kind,requested=modes):
 t,x,s=make(seed,kind)
 p,g,n=prepare(x,s,w)
 gates=dict(specialist=1.,equal=.5,select=float(g>.5),router=g,tolerant=g)
 out={}
 for mode in requested:
  calls=[]
  def ask(i):
   assert i in x and i not in calls and len(calls)<3
   calls.append(i)
   return (t>>i&1)^int(kind=='fault' and len(calls)==1+seed%3)
  if mode=='baseline':
   a,tr,score=solve(x,s,ask,'neural',scores=n);final=0.
  else:
   a,tr,score=infer(x,p,gates[mode],ask,.15 if mode=='tolerant' else 0)
   final=tr[-1][2]
  assert len(calls)==3
  out[mode]=(a,g,final,score,len(calls))
 return t,x,out
def simulate(start,N,conditions,file):
 with open(file,'w') as f:
  o=csv.writer(f);o.writerow('case id method prior posterior score calls state'.split())
  for kind in conditions:
   for j in range(N):
    t,x,out=episode(start+j,kind)
    for m,(a,g,z,score,cost) in out.items():
     o.writerow([kind,j,m,g,z,score,cost,'held' if a==None else 'right' if a==t else 'wrong'])
   f.flush()
if __name__=='__main__':simulate(390000,256,['shift','distorted','new','blend','synchronized','fault','alternate','missing','unanimous'],'pilot.csv')
