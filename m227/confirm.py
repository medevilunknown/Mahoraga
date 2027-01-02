from resolve import *
with np.load('neural.npz') as f:A,B,C=[f[k] for k in f.files]
modes=['fixed','reopen','rank','neural','challenge']
def run(seed,kind,fault=False):
 t,x,s=world(seed,kind)
 f=features(x,s)
 logit=np.maximum(0,f@A+B)@C
 out={}
 for m in modes:
  asked=[]
  def ask(j):
   assert j in x and j not in asked and len(asked)<3
   asked.append(j)
   return (t>>j&1)^int(fault and len(asked)==1+seed%3)
  out[m]=solve(x,s,ask,m,scores=logit if m in ['neural','challenge'] else f@W)
 return t,x,s,out
if __name__=='__main__':
 with open('confirm.csv','w') as f:
  o=csv.writer(f);o.writerow('kind id in_pool method calls score state'.split())
  for kind in ['clean','shift','distorted','new','alternate','missing','error']:
   for j in range(256):
    t,x,s,out=run(350000+j,'shift' if kind=='error' else kind,kind=='error')
    inside=int(t in pool(x,s))
    for m,(p,l,a) in out.items():o.writerow([kind,j,inside,m,len(l),a,'held' if p==None else 'right' if p==t else 'wrong'])
   f.flush()
