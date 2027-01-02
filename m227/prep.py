from randomize import randomized
from data import *
import csv
def replace(s,d):return ' '.join(d.get(t,t) for t in s.split())
def prep(lines,rows,qs,j):
 alias,F=randomized(rows,j)
 # Both paths use identical aliases and sort by extracted time.
 context=' '.join(replace(s,alias) for s,row in sorted(zip(lines,rows),key=lambda pair:pair[1][1]))
 inv={b:a for a,b in alias.items()}
 X=[]
 for q,y in qs:
  query=encode(replace(q,alias))
  X.append((encode(context)+query,[ids['.']]*4+query))
 return X,F,inv
def decode_output(row,inv):return replace(' '.join(vocab[i] for i in row),inv)
