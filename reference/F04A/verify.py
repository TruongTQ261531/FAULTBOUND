import random,json,math
from functools import lru_cache
from minimum import *
from itertools import combinations,product

@lru_cache(None)
def partitions(n):
    if n==0:return ((),)
    out=[]
    for p in partitions(n-1):
        out.append(p+((n-1,),))
        for i,g in enumerate(p):
            out.append(p[:i]+(g+(n-1,),)+p[i+1:])
    return tuple(out)

def mask(p,n):
    return sum(1<<(i*n+j) for g in p for i,j in combinations(g,2))

@lru_cache(None)
def lattice(m):
    pp=partitions(m)
    masks=[mask(p,m) for p in pp]
    parents=[[j for j,s in enumerate(masks) if s&u==u] for u in masks]
    return pp,masks,parents

def check(a,b,t):
    m=len(a)
    pp,masks,parents=lattice(m)
    score=[sum(min(b[i] for i in g)-min(a[i] for i in g)-t for g in p) for p in pp]
    if max(score)!=residual(a,b,t):raise ArithmeticError('residual')
    best=None
    deg=[0]*m
    for p,idx in zip(pp,parents):
        if all(score[j]<0 for j in idx):
            r=m-len(p)
            if best is None or r<best:best=r
            if r==1:
                i,j=next(g for g in p if len(g)==2)
                deg[i]+=1
                deg[j]+=1
    cert=linear_minimum(a,b,t)
    if best!=cost(minimum(a,b,t)) or best!=cost(cert) or best!=cost(slow(a,b,t)) or deg!=all_pairs(a,b,t):
        raise ArithmeticError((a,b,t,best,cert,deg,all_pairs(a,b,t)))
    if cert is not None:
        code=mask([sorted(cert)],m)
        if not all(v<0 for v,s in zip(score,masks) if s&code==code):raise ArithmeticError('bad witness')
    return len(pp),sum(map(len,parents))
def trial():
    rng=random.Random(20261218)
    cases=evidence=checks=0
    for m in range(1,8):
        candidates=[(tuple(rng.randrange(-5,8) for _ in range(m)),tuple(rng.randrange(-5,8) for _ in range(m))) for _ in range(60)]
        if m<=4:candidates.extend((seq[:m],seq[m:]) for seq in product(range(2),repeat=2*m))
        for a,b in candidates:
            for t in [-1,0,1,min(b)-min(a),min(b)-min(a)+1]:
                n,c=check(a,b,t)
                cases+=1
                evidence+=n
                checks+=c
    extra=0
    for m in (8,13,25,61,150):
        for _ in range(50):
            a=[rng.randrange(1,4*m) for _ in range(m)]
            b=[rng.randrange(4*m) for _ in range(m)]
            t=rng.randrange(-2,m+2)
            if not cost(linear_minimum(a,b,t))==cost(minimum(a,b,t))==cost(slow(a,b,t)):raise ArithmeticError('large')
            extra+=1
    print(json.dumps(dict(threshold_cases=cases,evidence_partitions=evidence,compatible_partition_pairs=checks,
                          larger_vs_reference=extra,disagreements=0),indent=2))
if __name__=='__main__':trial()
