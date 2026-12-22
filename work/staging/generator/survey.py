from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from collections import Counter,defaultdict
from common import *
TRIALS=[(3,20832,'tryWorldBook3'),(6,20833,'tryWorldBook4'),(8,20816,'tryWorldBook1'),(9,20701,'tryBook5')]
def load(n):
 q=W/'screens'/f'tryGenAccess{n}'
 def raw(k):return read(q/(k+'.txt'))
 def get(k):return [l.split('\t') for l in raw(k).split('\n') if l]
 from collections import Counter,defaultdict
 props=defaultdict(dict)
 for l in get('properties'):
  if len(l)==3:props[l[0]][l[1]]=l[2]
 obs=defaultdict(dict)
 for l in raw('objects').strip('\n').split('\n'):
  k,i,*parts=l.split('\t');obs[k][i]=parts
 ev=[]
 for l in raw('events').strip('\n').split('\n'):
  i,t,y,s,r=l.split('\t');ev.append(dict(id=i,kind=t,y=y,s=s,**dict(x.split('=',1) for x in r.split(';') if '=' in x)))
 by=lambda typ:[e for e in ev if e['kind']==typ]
 
 assert len(ev)==len(set(e['id'] for e in ev))==sum(int(c) for _,c in get('types')[1:])
 assert not [l for t in ('properties','access') for l in get(t) if l[0]=='failure']
 assert all(e['kind'] in props['history_event_type'].values() for e in ev)
 return props,obs,ev,get

