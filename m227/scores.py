import csv,sys
from collections import Counter
r=list(csv.DictReader(open(sys.argv[1]+'.csv')))
print('switches',Counter(x['switch'] for x in r))
for k in ['all']+sorted(set(x['case'] for x in r)):
 for m in ['stable','adaptive','served']:
  c=Counter(int(x[m]) for x in r if k=='all' or k==x['case'])
  print(k,m,c[1],c[-1],c[0],c[1]-3*c[-1])
