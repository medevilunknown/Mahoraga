from adapt import RULES,bit
import random,struct
from functools import lru_cache
ALL=tuple(p^e for p in RULES for e in [0]+[1<<i for i in range(16)])
assert len(set(ALL))==544
FULL=(1<<len(ALL))-1
ONE=[sum(bit(p,x)<<i for i,p in enumerate(ALL)) for x in range(16)]
MASK=65535
@lru_cache(maxsize=65536)
def consensus(s):
 if not s:return 0,0
 ones=sum((s&m==s)<<i for i,m in enumerate(ONE))
 zeros=sum((s&m==0)<<i for i,m in enumerate(ONE))
 return ones|zeros,ones
def infer(obs):
 s=FULL;seen=val=0
 for x,y in obs:
  if type(y)!=int or y not in [0,1] or type(x)!=int or x not in range(16):raise ValueError()
  if seen>>x&1 and bit(val,x)!=y:return 0,0,0,0
  seen|=1<<x;val|=y<<x
  s&=ONE[x] if y else FULL^ONE[x]
 return s,seen,val,len(obs)
def result(obs,method):
 s,seen,val,_=infer(obs)
 if not s:return 0,0
 if method=='direct':return seen,val
 return consensus(s)
def choose(obs,order,weights,method):
 s,seen,_,_=infer(obs)
 if not s:return
 known,_=result(obs,method)
 left=[i for i in order if not bit(known,i)]
 if not left:return
 if method=='random':return left[0]
 if method=='direct':return max(left,key=lambda i:weights[i])
 def score(i):
  a=s&ONE[i];b=s^a
  split=a.bit_count()*b.bit_count()
  if method=='split':return split
  def gain(z):
   new=consensus(z)[0]&~known
   return z.bit_count()*sum(w for j,w in enumerate(weights) if new>>j&1)
  return gain(a)+gain(b),split
 return max(left,key=score)
def collect(teacher,order,weights,method,budget=8):
 obs=[]
 while len(obs)<budget:
  x=choose(obs,order,weights,method)
  if x is None:break
  obs.append((x,teacher(x)))
 return obs
def predict(obs,x,method='weighted'):
 k,v=result(obs,method)
 return bit(v,x) if bit(k,x) else None
def store(obs):
 s,seen,val,n=infer(obs)
 if n!=seen.bit_count():raise ValueError('inconsistent or repeated')
 return struct.pack('<HHHH',seen,val,seen^MASK,val^MASK)
def restore(raw):
 seen,val,a,b=struct.unpack('<HHHH',raw)
 if seen^a!=MASK or val^b!=MASK or val&~seen:raise ValueError('damaged')
 obs=[(i,bit(val,i)) for i in range(16) if bit(seen,i)]
 return obs
