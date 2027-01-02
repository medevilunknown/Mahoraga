import csv,sys
from collections import Counter,defaultdict
def report(file):
 rows=list(csv.DictReader(open(file)))
 counts=defaultdict(Counter)
 for a in rows:
  c=counts[a['case'],a['method']];c[a['state']]+=1
  c['changed']+=int(a['method']=='router' and (float(a['prior'])>.5)!=(float(a['posterior'])>.5))
 for k,c in counts.items():
  print(*k,c['right'],c['wrong'],c['held'],c['changed'])
if __name__=='__main__':report(sys.argv[1])
