"""Exact paired global bounds. Python 3.10+, integer or Fraction coordinates."""
from fractions import Fraction as Q

def _validate(a,b):
    if not a or len(a)!=len(b):
        raise ValueError("expected two nonempty aligned coordinate arrays")
    if any(type(x) not in (int,Q) for v in (a,b) for x in v):
        raise TypeError("use Python integers or fractions")

def _select(x,k):
    # Median of medians in groups of five, including repeated values.
    while len(x)>40:
        med=[sorted(x[i:i+5])[2] for i in range(0,len(x)-4,5)]
        pivot=_select(med,len(med)//2)
        smaller=[v for v in x if v<pivot]
        if k<len(smaller):
            x=smaller
        else:
            larger=[v for v in x if v>pivot]
            if k<len(x)-len(larger):
                return pivot
            k-=len(x)-len(larger)
            x=larger
    return sorted(x)[k]

def excess(a,b,t,with_witness=False):
    """max over partitions of numerator - t * block count (before normalization)."""
    _validate(a,b)
    if type(t) is not int:
        t=Q(t)
        if t.denominator==1: t=t.numerator
    j=min(range(len(a)),key=b.__getitem__)
    gain=0
    penalty=a[j]
    q=j
    for i in range(len(a)):
        if i==j:
            continue
        x=max(0,b[i]-a[i]-t)
        gain+=x
        if a[i]+x<penalty:
            penalty=a[i]+x
            q=i
    result=b[j]-t+gain-penalty
    if not with_witness:
        return result
    singles=[i for i in range(len(a)) if i!=j and i!=q and b[i]-a[i]>t]
    taken=set(singles)
    return result, tuple((i,) for i in singles)+(tuple(i for i in range(len(a)) if i not in taken),)

def upper(a,b,*,presort=False):
    """Compute the exact unrestricted-k upper mean without sorting all deltas."""
    _validate(a,b)
    j=min(range(len(a)),key=b.__getitem__)
    pool=[(b[i]-a[i],a[i],b[i]) for i in range(len(a)) if i!=j]
    if presort: pool.sort(key=lambda x:x[0])
    base,npos,amin,bmin=b[j],0,a[j],None
    while pool:
        if presort:
            pivot=pool[len(pool)//2][0]
        elif len(pool)<=40:
            pivot=sorted(d for d,x,y in pool)[len(pool)//2]
        else:
            # Drop at least 3*floor(floor(n/5)/2) on either side.
            med=[sorted((pool[i][0],pool[i+1][0],pool[i+2][0],pool[i+3][0],pool[i+4][0]))[2]
                 for i in range(0,len(pool)-4,5)]
            pivot=_select(med,len(med)//2)
        s=base-(1+npos)*pivot
        cost=amin if bmin is None else min(amin,bmin-pivot)
        for d,x,y in pool:
            if d>pivot:
                s+=d-pivot
                if y-pivot<cost: cost=y-pivot
            elif x<cost: cost=x
        if s==cost:
            return Q(pivot)
        if s>cost:  # root larger, all <=pivot have zero gain at root
            rest=[]
            for d,x,y in pool:
                if d<=pivot:
                    if x<amin: amin=x
                else:
                    rest.append((d,x,y))
        else:
            rest=[]
            for d,x,y in pool:
                if d>=pivot:
                    npos+=1
                    base+=d
                    if bmin is None or y<bmin: bmin=y
                else:
                    rest.append((d,x,y))
        pool=rest
    root=Q(base-amin,npos+1)
    return root if not npos else max(root,Q(base-bmin,npos))

def interval(a,b):
    return -upper(b,a),upper(a,b)

def certificate(a,b,denom):
    """Check both attaining partitions and the V4 all-k reference."""
    from faultbound import value,bounds
    if denom<=0:
        raise ValueError('nonpositive denominator')
    low,high=interval(a,b)
    ref=bounds(a,b)
    if ref.global_interval()!=(low,high):
        raise ArithmeticError("V4 disagreement")
    entries=[]
    for x,y,t in [(b,a,-low),(a,b,high)]:
        z,w=excess(x,y,t,True)
        if z!=0 or value(x,y,w)!=t or sorted(i for g in w for i in g)!=list(range(len(a))):
            raise ArithmeticError("witness or residual failure")
        entries.append(w)
    one,all_=ref.at(1)[0],ref.at(len(a))[0]
    agree=one*all_>0
    h=Q(denom,50)
    ks=[k for k in range(1,len(a)+1) if agree and
        (-ref.at(k)[0] if one>0 else ref.at(k)[1])>=h]
    return dict(low=str(low/denom),high=str(high/denom),single=str(one/denom),
                unique=str(all_/denom),agree=agree,material_possible=bool(ks),
                sign_identified=low>0 or high<0,material_k=ks,
                witnesses=entries)
