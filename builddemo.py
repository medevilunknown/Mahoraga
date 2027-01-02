from decode import *
import json,base64
P=load('m227/fit18101_1')
W=[]
for a in P:
 s=abs(a).max(1,keepdims=True)/127
 q=np.rint(a/s).astype('i1')
 W.append([*q.shape,base64.b64encode(q.tobytes()).decode(),s.ravel().tolist()])
 a[:]=q*s
html=open('demo.html').read().replace('=DATA;', '='+json.dumps([vocab,people,places,W])+';')
open('Mahoraga-Local.html','w').write(html)
cases=[]
r=random.Random(228)
for i in range(12):
 a,d=r.sample(people,2);b,c,e,f=r.sample(places,4)
 if i==0:a,b,c,d,e,f='ava rome paris ben lima oslo'.split()
 for p in (a,d):
  for j in range(2):
   s=f'{a} was in {b} . {d} was in {e} . {a} moved to {c} . {d} moved to {f} . '+prompts[j][0].replace('@',p)
   for w in WIDTHS:cases.append([s,w,text(greedy(P,w,[(encode(s),[])],None)[0])])
open('/tmp/check.js','w').write(html.split('<script>')[1].split('const el=')[0]+'const cases='+json.dumps(cases)+';console.log(cases.slice(0,8), cases.filter(([s,w,y])=>generate(s,w)!==y).length)')
