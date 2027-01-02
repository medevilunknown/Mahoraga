from learn import *
def panel(seed,n):
 r=random.Random(seed)
 for j in range(n):
  p=[]
  while len(p)<6:
   w=''.join(r.choices(string.ascii_lowercase,k=r.randint(3,9)))
   if w not in vocab+p:p.append(w)
  facts=[(p[i],t,p[2+2*t+i]) for i in range(2) for t in range(2)]
  r.shuffle(facts)
  base=[r.choice((initial,changed)[t]) for a,t,c in facts]
  novel=[r.choice((['@ lived in # .','at first @ was in # .'],['@ went to # .','later @ moved to # .'])[t]) for a,t,c in facts]
  def make(templates):return [s.replace('@',a).replace('#',c) for s,(a,t,c) in zip(templates,facts)]
  qs=[(r.choice(rephrased[t]).replace('@',a),a+(' was in ' if t==0 else ' is in ')+c+' .') for a,t,c in facts]
  yield facts,make(base),make(novel),qs
def stress(seed,n):
 H=load_heads()
 from collections import Counter
 count={}
 for j,(gold,base,novel,q) in enumerate(panel(seed,n)):
  for kind,ls,g in [('clean',base,2),('novel',novel,1+j%2*2),('resize',novel,1+j%2*2),('negated',[s.replace(' in ',' not in ').replace(' to ',' not to ') for s in base],2),('unknown',[a+(' resided in ' if t==0 else ' relocated to ')+c+' .' for a,t,c in gold],2)]:
   im=render(ls,g)
   out=scan(shrink(im) if kind=='resize' else im,H)
   a=extract(out,H,False);b=extract(out,H)
   count.setdefault(kind,Counter()).update(dict(total=1,pixels=int(out==ls),raw=int(bool(a)),strict=int(bool(b)),correct=int(b==gold and kind not in ['negated','unknown'])))
 print(count)
if __name__=='__main__':stress(21701,96)
