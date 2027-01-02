"""Read-only, narrow timestamp adapter. No system access, input is a string."""
from datetime import datetime,timezone,timedelta
import re,csv,random,numpy as np
stamp=re.compile(r'(?<!\d)\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?: UTC|Z|[+-]\d{2}:\d{2})(?!\w)')
def terms(s):return set(re.findall('[a-z]+',stamp.sub(' ',s).lower()))
def train():
 texts=['unix epoch for','convert to unix seconds','what is the unix epoch timestamp for','give unix time for','epoch seconds at','show unix timestamp of','report unix seconds for','epoch time in seconds for','what is local time','return date','find event','show event source','format date','give time in utc','what is the hour','report timezone','show milliseconds','convert to iso format']
 voc=sorted(set.union(*(terms(s) for s in texts)))
 X=np.array([[1]+[int(k in terms(s)) for k in voc] for s in texts],float)
 w=np.linalg.solve(X.T@X+.25*np.eye(len(voc)+1),X.T@np.array([1]*8+[-1]*10))
 np.savez('clock.npz',w=w,voc=voc)
def respond(q):
 ms=stamp.findall(q)
 if len(ms)!=1:return None
 if not re.fullmatch(r"(?:convert @ to unix epoch seconds|(?:give the unix epoch seconds at|compute unix timestamp for|turn this into epoch seconds|unix time of) @)",stamp.sub("@",q).lower().strip()):return None
 if terms(q)&{'not','never','milliseconds','millis','microseconds','ignore','instead','nanoseconds','except','without','plus','minus','before','after'}:return None
 if not terms(q)&{'unix','epoch'}:return None
 with np.load('clock.npz') as f:
  if np.dot(f['w'],[1]+[int(k in terms(q)) for k in f['voc']])<.25:return None
 try:
  dt=datetime.fromisoformat(ms[0].replace(' UTC','+00:00').replace('Z','+00:00'))
  return str(int(dt.timestamp()))
 except (ValueError,OverflowError):return None
if __name__=='__main__':
 train()
 r=random.Random(226);rows=[]
 for j in range(240):
  value=r.randrange(946684800,2051222400)
  zone=timezone(timedelta(minutes=r.choice([-480,-210,0,330,345,600])))
  dt=datetime.fromtimestamp(value,zone).isoformat()
  prompt=['give the unix epoch seconds at ','compute unix timestamp for ','turn this into epoch seconds ','unix time of '][j%4]+dt
  rows.append(('valid',respond(prompt)==str(value)))
  bad=['epoch seconds for '+dt[:-6],'unix timestamp of '+dt+' and '+dt,'unix milliseconds for '+dt,'do not give unix seconds for '+dt,'unix time for 2026-02-30 01:01:01 UTC','show timezone for '+dt][j%6]
  rows.append(('reject',respond(bad)==None))
 for k in ('valid','reject'):print(k,sum(b for a,b in rows if a==k),240)
 print('public conversion matches',respond('convert 2026-06-27 14:28:11 UTC to Unix epoch seconds')=='1782570491')
 print('negation probe accepted',respond('avoid converting this to unix seconds 2026-06-27 14:28:11 UTC')!=None)
