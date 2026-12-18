from support import support,matching
from linear import interval,upper,excess
from faultbound import bounds
from fractions import Fraction as F
import random,json
rng=random.Random(310712)
counts=dict(instances=0,thresholds=0)
def check(a,b):
 m=len(a)
 c=matching(a,b);v=bounds(a,b)
 assert c==[v.at(k)[1]*k for k in range(1,m+1)]
 assert all(2*y>=x+z for x,y,z in zip(c,c[1:],c[2:]))
 lo,hi=interval(a,b)
 assert (lo,hi)==v.global_interval()==(-upper(b,a,presort=True),upper(a,b,presort=True))
 assert interval(b,a)==(-hi,-lo)
 perm=list(range(m));rng.shuffle(perm)
 assert interval([a[i]*10**22 for i in perm],[b[i]*10**22 for i in perm])==(lo*10**22,hi*10**22)
 r=rng.randrange(m)
 for t in set([F(0),F(1,50),F(-1,50),F(c[r],r+1),hi,hi+F(1,10**9),F(rng.randrange(-100,100),7)]):
  feasible=[k for k,z in enumerate(c,1) if z>=t*k]
  got=support(a,b,t)
  assert feasible==([] if got is None else list(range(got[0],got[1]+1))),(a,b,t,got,feasible)
  assert excess(a,b,t)==max(z-t*k for k,z in enumerate(c,1))
  counts['thresholds']+=1
 counts['instances']+=1
for n in [1,2,3,4,5,6,7,8,18,41,42,87,211]:
 for _ in range(75 if n<50 else 12):
  check(*[[rng.randint(-12,12) for _ in range(n)] for j in range(2)])
 check([0]*n,[0]*n)
# serial zero-cost ties plus a very large duration
a=[0,0,10**35,2*10**35];b=[2*10**35,0,10**35,0]
check(a,b)
print(json.dumps(dict(seed=310712,scope='new synthetic support and assignment checks',**counts)))
