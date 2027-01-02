import random,re
people='ava ben ria max mia sam leo kim'.split()
places='rome lima paris oslo pune delhi dubai tokyo sofia berlin cairo perth'.split()
initial=['@ was in # .','@ started in # .','at first @ lived in # .']
changed=['@ moved to # .','@ now lives in # .','later @ went to # .']
prompts=[['where was @ before ?','where did @ live at first ?','give the first location of @ .','tell me where @ started .'],['where is @ now ?','where does @ live now ?','give the current location of @ .','tell me where @ lives now .']]
rephrased=[['before the move where was @ ?','where did @ live before ?','tell me the first location of @ .'],['now where is @ ?','where does @ live at present ?','tell me the current location of @ .']]
# Revised to isolate word order from unseen vocabulary.
rephrased[0][0]='at first where was @ ?';rephrased[1][1]='where now does @ live ?'
vocab=['<pad>','<unk>']+sorted(set(people+places+' '.join(initial+changed+sum(prompts,[])).replace('@','').replace('#','').split()))
ids={a:i for i,a in enumerate(vocab)}
def tokens(s):return re.findall(r"[a-z]+|[.?]|[^\s]",s.lower())
def encode(s):return [ids.get(t,1) for t in tokens(s)]
def text(x):return ' '.join(vocab[i] for i in x).replace(' .','.').replace(' ?','?')
def world(r):
 p=r.sample(people,2);c=r.sample(places,4)
 lines=[]
 for j,pool in enumerate((initial,changed)):
  for i in r.sample(range(2),2):
   lines.append(r.choice(pool).replace('@',p[i]).replace('#',c[2*j+i]))
 return p,c,lines
def build(w,r,i,t,group='known'):
 p,c,ls=w
 if group=='reverse':ls=ls[2:]+ls[:2]
 if group=='newwords':q=('where was @ previously ?','where is @ currently ?')[t]
 else:q=r.choice((rephrased if group=='reword' else prompts)[t])
 x=' '.join(ls+[q.replace('@',p[i])])
 y=p[i]+(' was in ' if t==0 else ' is in ')+c[2*t+i]+' .'
 return x,y
def training(r,n):
 a=[]
 for _ in range(n):
  w=world(r)
  i=r.randrange(2);t=r.randrange(2)
  a.append(build(w,r,i,t))
 return a
def held():
 r=random.Random(116000);worlds=[world(r) for _ in range(128)]
 for group in ['known','reword','reverse','newwords']:
  q=random.Random(116001)
  yield group,[build(w,q,i,t,group) for w in worlds for i in range(2) for t in range(2)]
