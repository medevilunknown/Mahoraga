from decode import *
from study import render,Image
import string
alphabet=' .'+string.ascii_lowercase
def shrink(im):
 return im.convert('L').resize(tuple(round(v*.75) for v in im.size),2).resize(im.size,2)
def crop(im,gap):
 p=np.asarray(im.convert('L'),dtype='f')
 return 1-np.stack([p[8+i*(8+gap):16+i*(8+gap),8:-8].reshape(8,-1,5).transpose(1,0,2) for i in range(4)]).reshape(4,-1,40)/255
def ridge(a,b):
 x=np.array(a,dtype='f');y=np.array(b,dtype='f')
 return np.linalg.solve(x.T@x+np.eye(x.shape[1])*.05,x.T@y).astype('f')
def vocab_of(rows):
 from collections import Counter
 return sorted(w for w,n in Counter(t for s,_,_ in rows for t in s.split()).items() if n>=15)
def features(s,v):
 words=s.split()
 e=np.eye(len(v)+2,dtype='f')
 x=np.array([e[v.index(w) if w in v else -1] for w in words])
 p=np.vstack([e[-2],x,e[-2]])
 return np.hstack([p[:-2],x,p[2:]]),x.sum(0)
def train():
 r=random.Random(21700);X=[];Y=[]
 for i in range(120):
  n=r.randint(15,38);lines=[''.join(r.choices(alphabet,k=n)) for _ in range(4)]
  g=r.choice([0,2,4]);im=render(lines,g)
  for a in [im,shrink(im)]:
   X.extend(crop(a,g).reshape(-1,40))
   Y.extend([alphabet.index(w) for w in ''.join(lines)])
 A=ridge(X,np.eye(len(alphabet))[Y])
 rows=[]
 for j in range(2):
  for sample in (initial,changed)[j]:
   for k in range(40):
    s=sample.replace('@','person'+str(k)).replace('#','city'+str(k))
    rows.append((s,[['@','#'].index(w)+1 if w in ['@','#'] else 0 for w in sample.split()],j))
 v=vocab_of(rows);X=[];Y=[];U=[];V=[]
 for s,t,j in rows:
  x,u=features(s,v);X.extend(x);U.append(u);Y.extend(t);V.append(j)
 np.savez('learned.npz',glyph=A,role=ridge(X,np.eye(3)[Y]),when=ridge(U,np.eye(2)[V]),lex=v)
def load_heads():
 with np.load('learned.npz') as f:return f['glyph'],f['role'],f['when'],list(f['lex'])
def scan(im,H):
 if im.width<=16 or im.width>320 or (im.width-16)%5 or im.height not in range(48,64,3):return
 g=(im.height-48)//3
 words=(crop(im,g)@H[0]).argmax(2)
 lines=[''.join(alphabet[i] for i in row).rstrip() for row in words]
 ref=render(lines,g)
 if ref.size==im.size:
  for a in [ref.convert('L'),shrink(ref)]:
   if np.array_equal(np.asarray(im.convert('L')),np.asarray(a)):return lines
def extract(lines,H,strict=True):
 if not lines or len(lines)!=4:return
 _,R,T,v=H;out=[]
 for s in lines:
  if not s.split():return
  x,u=features(s,v);labels=(x@R).argmax(1).tolist()
  if labels.count(1)!=1 or labels.count(2)!=1:return
  if strict and (sum(w not in v for w in s.split())!=2 or any((w in v)!=(l==0) for w,l in zip(s.split(),labels))):return
  out.append((s.split()[labels.index(1)],int((u@T).argmax()),s.split()[labels.index(2)]))
 if len(set(a for a,t,b in out))!=2 or len(set(b for a,t,b in out))!=4 or len(set((a,t) for a,t,b in out))!=4:return
 return out
def bind(rows):
 # Preserve source order within each time, no access to requested answer.
 rows=sorted(rows,key=lambda z:z[1])
 names=list(dict.fromkeys(a for a,t,b in rows));cities=[b for a,t,b in rows]
 alias=dict(zip(names+cities,people[:2]+places[:4]))
 if len(alias)!=6:return
 F=np.eye(22,dtype='f')[[[names.index(a),8+t,10+cities.index(b)] for a,t,b in rows]].sum(1)
 return alias,F
if __name__=='__main__':train();print(load_heads()[-1])
