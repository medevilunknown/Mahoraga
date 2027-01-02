"""Offline time normalization only. Inputs are numeric timestamp metadata."""
from prep import *
import csv,itertools
from datetime import datetime,timezone
events=[["3702","Jun 27, 2026 21:28:12.192959000 +07"],["8800","Jun 27, 2026 21:28:36.935784000 +07"],["9590","Jun 27, 2026 21:29:09.982031000 +07"],["12133","Jun 27, 2026 21:29:32.411803000 +07"]]
def normalize(row):
 i,s=row
 dt=datetime.strptime(s[:s.index('.')+7]+s[-4:]+'00','%b %d, %Y %H:%M:%S.%f %z')
 return i,dt.astimezone(timezone.utc)
def group(events):
 rows=[normalize(z) for z in events]
 if len(set(i for i,t in rows))!=4 or len(set(t for i,t in rows))!=4:return None
 minutes=sorted(set(t.strftime('%H:%M') for i,t in rows))
 if len(minutes)!=2:return None
 out=[]
 for k,m in zip(('alpha','beta'),minutes):
  members=sorted((t,i) for i,t in rows if t.strftime('%H:%M')==m)
  if len(members)!=2:return None
  for j,(t,i) in enumerate(members):out.append((k,j,'frame'+i))
 return out
def demo():
 # Direct core test of the public time-conversion subtask, with the UTC timestamp supplied.
 question='convert 2026-06-27 14:28:11 UTC to Unix epoch seconds'
 q=encode(question)
 expected='1782570491'
 print('prompt tokens, unknown',len(q),q.count(1))
 print('helper verified',str(int(datetime.fromisoformat('2026-06-27T14:28:11+00:00').timestamp()))==expected)
 # Frozen source order is chronological. Test shuffled inputs independently.
 truth=['frame'+u[0] for u in events]
 X=[];F=[];D=[];Y=[]
 for j,order in enumerate(itertools.permutations(events)):
  rows=group(order)
  assert [b for a,i,b in rows]==truth
  for k,(a,i,b) in enumerate(rows):
   prompt=rephrased[i][j%3].replace('@',a)
   xx,f,d=prep([],rows,[(prompt,None)],j+22600)
   X+=xx;F.append(f);D.append(d);Y.append(a+(' was in ' if i==0 else ' is in ')+truth[k]+' .')
 assert group(events[:3]+events[:1]) is None
 with open('timeline.csv','w') as f:
  o=csv.writer(f);o.writerow('seed width native_exact native_output mapped_exact total'.split())
  for seed in (18101,18102,18103):
   P=load(f'fit{seed}_1')
   M=np.array(F)@np.load(f'joint{seed}.npy')
   for w in WIDTHS:
    direct=text(greedy(P,w,[(q,[])],None)[0])
    pred=greedy(P,w,X,M)
    hits=sum(decode_output(row,d)==y for row,d,y in zip(pred,D,Y))
    o.writerow([seed,w,int(direct==expected),direct,hits,len(Y)])
if __name__=='__main__':demo()
