"""Only 16-state pure Boolean functions. The learner receives claims and a call-limited test interface."""
from guards import wide
from itertools import combinations
from functools import lru_cache
MASK=65535
def compile_rules():
 leaves=[sum(((x>>i)&1)<<x for x in range(16)) for i in range(4)]
 terms={m:'abcd'[i] for i,m in enumerate(leaves)}
 for i,j in combinations(range(4),2):
  terms[leaves[i]&leaves[j]]='abcd'[i]+'*'+'abcd'[j]
 # Grow only by appending an unused term. Store one description per truth table.
 forms={0:'0',MASK:'1'}
 for k,t in terms.items():
  for p,e in list(forms.items()):
   n=e+' ^ '+t
   if n.count('*')<=2:forms.setdefault(p^k,n)
 return forms
forms=compile_rules()
families={'legacy':tuple(wide),'built':tuple(forms),'union':tuple(sorted(set(wide)|set(forms)))}
@lru_cache(maxsize=8192)
def candidates(domain,shown,claims):
 return tuple(p for p in families[domain] if ((p^claims)&shown).bit_count()<=1)
def agreement(c):
 if not c:return 0,0
 lo=MASK;hi=0
 for p in c:lo&=p;hi|=p
 return MASK^(hi^lo),lo
def votes(records,distinct):
 if distinct:
  roots={}
  for src,val in records:
   if src in roots and roots[src]!=val:raise ValueError('conflicting copies')
   roots[src]=val
  labels=list(roots.values())
 else:labels=[v for _,v in records]
 if len(labels)%2==0:raise ValueError('tie possible')
 return int(2*sum(labels)>len(labels))
def solve(records,order,lab,domain,policy,budget=4):
 shown=sum(1<<x for x in order)
 claim=sum(votes(records[x],policy!='majority')<<x for x in order)
 if policy in ('majority','lineage'):
  c=[p for p in families[domain] if not (p^claim)&shown]
 else:c=list(candidates(domain,shown,claim))
 initial=len(c);checks={};trace=[]
 for step in range(budget if policy in ('random','target') else 0):
  if not c:break
  pool=[x for x in order if x not in checks]
  def score(x):
   n=sum((p>>x)&1 for p in c)
   return n*(len(c)-n),sum(((p^claim)>>x)&1 for p in c)
  x=max(pool,key=score) if policy=='target' else pool[0]
  y=lab(x);checks[x]=y
  c=[p for p in c if (p>>x)&1==y]
  trace.append((x,y,len(c)))
 # Never infer corrections from a lone candidate unless the changed bit was tested.
 known,value=agreement(c)
 for x in order:
  if (claim^value)&(1<<x) and x not in checks:known&=~(1<<x)
 if c and not any(not (p^claim)&shown for p in c) and not any(((claim>>x)&1)!=y for x,y in checks.items()):
  known&=shown
 return known,value,claim,trace,initial,c
