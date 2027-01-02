from bridge import *
def greedy(P,w,X,M):
 x=[a[int(M is not None)].copy() for a in X]
 turn=np.array(list(map(len,x)));b=len(x)
 for j in range(5):
  n=max(turn)+j;arr=np.zeros((b,n),int)
  for k,line in enumerate(x):arr[k,:len(line)]=line
  p=run(P,arr,w,(np.arange(b)*n+turn+j-1,None),layout=1,turn=turn,mem=M)
  for a,y in zip(x,p.argmax(1)):a.append(y)
 return np.array([a[-5:] for a in x])
