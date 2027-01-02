import timeline as t
import numpy as np,csv
original=t.load
def compress(a,b):
 if mode=='group16' and a.shape[1]%16==0 and a.shape[1]>16:
  x,n=compress(a.reshape(-1,16),4)
  return x.reshape(a.shape),n
 if b==32:return a,a.nbytes
 m=2**(b-1)-1
 s=np.maximum(abs(a).max(axis=1,keepdims=True)/m,1e-10).astype('f')
 q=np.rint(a/s).astype(np.int8)
 if b==4:
  packed=(q.ravel()[0::2]&15)|((q.ravel()[1::2]&15)<<4)
  z=np.stack([(packed<<4)>>4,packed>>4],axis=-1).reshape(q.shape)
  assert np.array_equal(q,z)
 else:packed=z=q
 return z*s,packed.nbytes+s.nbytes
for mode in ['32','8','4','ff4','attn4','group16']:
 def loader(name):
  vals=[compress(a,(4 if i in ([4,5,8,9] if mode=='ff4' else [2,3,6,7]) else 8) if mode.endswith('4') and len(mode)>1 else (4 if mode=="group16" else int(mode))) for i,a in enumerate(original(name))]
  sizes.append(sum(n for a,n in vals))
  return [a for a,n in vals]
 sizes=[]
 t.load=loader
 t.demo()
 rows=list(csv.DictReader(open('timeline.csv')))
 print(mode,sizes[0],*[sum(int(r['mapped_exact']) for r in rows if r['width']==w) for w in ('64','128')])
 import os
 os.replace('timeline.csv','scores-'+mode+'.csv')
