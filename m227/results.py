from collections import Counter
import csv
for case in ('slow','fast'):
 r=list(csv.DictReader(open(case+'.csv')))
 print(case,Counter((a['previous'],a['choice']) for a in r if a['previous']!=a['choice']))
 for m in ['stable','adaptive','original','guarded']:
  c=Counter(int(a[m]) for a in r)
  print(m,c[1],c[-1],c[0],c[1]-3*c[-1])
 print('retained',sum(a['choice']=='1' and a['case']=='new' for a in r))
