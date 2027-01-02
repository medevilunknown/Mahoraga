from learn import *
def randomized(rows,j):
 r=random.Random(21704000+j)
 ppl=r.sample(range(8),2);cities=r.sample(range(12),4)
 alias={}
 for a,t,b in rows:
  if a not in alias:alias[a]=people[ppl.pop()]
  alias[b]=places[cities.pop()]
 F=np.eye(22,dtype='f')[[[people.index(alias[a]),8+t,10+places.index(alias[b])] for a,t,b in sorted(rows,key=lambda x:x[1])]].sum(1)
 return alias,F
