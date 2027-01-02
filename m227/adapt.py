"""Finite binary selectors. Only fixed-width data, no execution of learned code."""
import random,re,struct
def bit(rule,x):
 if type(x)!=int or x not in range(16):raise ValueError('out of domain')
 return (rule>>x)&1
def parity(mask,base):
 return sum((base^((mask&x).bit_count()%2))<<x for x in range(16))
RULES=tuple(parity(m,b) for m in range(16) for b in range(2))
def fit(obs):
 def errors(p):return sum(bit(p,x)!=y for x,y in obs)
 score=min(map(errors,RULES))
 return [p for p in RULES if errors(p)==score]
def propose(teacher,r,mode):
 pool=r.sample(range(16),16);obs=[];models=list(RULES)
 for j in range(5):
  def split(x):
   n=sum(bit(p,x) for p in models)
   return n*(len(models)-n)
  x=max(pool,key=split) if mode=='active' else pool[0]
  pool.remove(x);obs.append((x,teacher(x)))
  models=fit(obs)
 return models[0],pool,obs
def check(rule,tests,oracle):
 return all(bit(rule,x)==y for x,y in [(x,oracle(x)) for x in tests])
def audit(guess,oracle):
 # Validate all inputs with a separate grader. Repair by synthesizing an exception mask.
 labels=[oracle(x) for x in range(16)]
 if any(type(y)!=int or y not in (0,1) for y in labels):return None
 delta=sum((bit(guess,x)!=y)<<x for x,y in enumerate(labels))
 return guess^delta
def acquire(teacher,grader,confirm,seed):
 p,_,obs=propose(teacher,random.Random(seed),'active')
 rule=audit(p,grader)
 if rule is not None and check(rule,range(16),confirm):return rule
class Bank:
 # 16 records, 12 ASCII bytes for the key, uint16 table and complement
 def __init__(self,raw=None):
  self.data=bytearray(256 if raw is None else raw)
  if len(self.data)!=256:raise ValueError()
 def records(self):
  for i in range(16):
   name,p,q=struct.unpack_from('<12sHH',self.data,16*i)
   if name.strip(b'\0') and p^q==65535:yield i,name.rstrip(b'\0').decode(),p
 def find(self,name):
  return next((p for i,k,p in self.records() if name==k),None)
 def install(self,name,p,slot):
  if not re.fullmatch('[a-z]{1,12}',name) or self.find(name)!=None or not 0<=slot<16 or p is None:raise ValueError()
  old=bytes(self.data[16*slot:16*slot+16])
  struct.pack_into('<12sHH',self.data,16*slot,name.encode(),p,p^65535)
  return old
 def revoke(self,slot):
  if not 0<=slot<16:raise ValueError()
  self.data[16*slot:16*slot+16]=bytes(16)
