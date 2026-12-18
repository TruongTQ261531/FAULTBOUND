import sys,json,random,copy,itertools as it
from fractions import Fraction as F
from pathlib import Path
from lrts_pair import pair,run,PILOT
from links import link_values
assert __debug__
root=Path(sys.argv[1])
old=PILOT['1010']
PILOT['1010']=(874,2,'0.111','0.222','0.333')
q=run(root)
assert q['coverage']=='3/3' and not any(q['matched']['1010']['local_consistency'])
PILOT['1010']=old
a=[dict(name='A',duration=2,outcome=1,last_outcome=0),dict(name='B',duration=0,outcome=0,last_outcome=0)]
b=copy.deepcopy(a);b[1]['last_outcome']=1
try:pair(a,b)
except ValueError:pass
else:raise AssertionError('history not checked')
def parts(items):
 if not items:yield [];return
 for r in parts(items[1:]):
  yield [[items[0]]]+r
  for j in range(len(r)):yield r[:j]+[[items[0]]+r[j]]+r[j+1:]
def groups(n):return list(parts(list(range(n))))
rng=random.Random(2945);nt=nc=0
for m in range(2,8):
 for _ in range(8):
  a,b=([rng.randrange(10) for i in range(m)] for _ in range(2));t=F(rng.randrange(-6,7),3)
  g=groups(m)
  scored=[(p,sum(min(b[i] for i in s)-min(a[i] for i in s)-t for s in p)) for p in g]
  for i,h,v in link_values(a,b,t):
   assert v==max(z for p,z in scored if any(i in s and h in s for s in p))
   nc+=1
# One group tied across all tests, then two groups. Check fixed-partition extrema by enumeration.
for m in (2,3,4):
 n=m+2
 for trial in range(6):
  dur=[rng.randrange(15) for i in range(n)]
  ix=list(range(n));rng.shuffle(ix)
  cut=trial%n;blocks=(ix[:cut],ix[cut:])
  def schedules(early):
   def gen(g):
    if early is None:return it.permutations(g)
    p=[v for v in g if v>=m]
    return ((list(f)+p if early else p+list(f)) for f in it.permutations([v for v in g if v<m]))
   return [list(l)+list(r) for l,r in it.product(*map(gen,blocks))]
  for gs in groups(m):
   for costs in (dur,[1]*n):
    def val(order):
     starts=[];s=0;found=set()
     for ix0 in order:
      for j,g in enumerate(gs):
       if j not in found and ix0 in g:starts.append(2*s+costs[ix0]);found.add(j)
      s+=costs[ix0]
     return sum(starts)
    vals=list(map(val,schedules(None)))
    assert min(vals)==min(map(val,schedules(True))) and max(vals)==max(map(val,schedules(False)))
    nt+=1
print(json.dumps(dict(source='new local tests',changed_references_accepted=True,history_mutation_rejected=True,contraction_oracles=nc,tie_oracles=nt)))
