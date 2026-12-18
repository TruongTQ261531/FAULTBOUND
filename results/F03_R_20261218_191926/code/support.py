"""Threshold support in k. Requires aligned integer coordinates and exact t."""
from linear import _select,excess
def maybe_min(u,v):return v if u is None else u if v is None else min(u,v)
def boundary(a,b,t,peak,left):
    # Cut after s singleton candidates in descending (delta, id).
    j=min(range(len(a)),key=b.__getitem__)
    pool=[(b[i]-a[i],i) for i in range(len(a)) if i!=j]
    count=total=0
    pre_b=None
    post_a=a[j]
    post_d=None
    answer=peak
    while pool:
        pivot=_select(pool,len(pool)//2)
        top=[v for v in pool if v>pivot]
        rest=[v for v in pool if v<pivot]
        k=count+len(top)+2
        s=total+pivot[0]+sum(d for d,i in top)
        B=maybe_min(pre_b,min([b[pivot[1]]]+[b[i] for d,i in top]))
        A=min([post_a]+[a[i] for d,i in rest])
        nxt=max((d for d,i in rest),default=post_d)
        val=b[j]+s+max(-A,nxt-B) if nxt is not None else b[j]+s-A
        yes=val>=k*t
        if yes:answer=(min if left else max)(answer,k)
        if (yes and left) or (not yes and k>peak):
            pool=top
            post_a=min(A,a[pivot[1]])
            post_d=pivot[0]
        else:
            pool=rest
            count=k-1
            total=s
            pre_b=B
    if left and b[j]-min(a)>=t:return 1
    return answer
def support(a,b,t):
    """All k with paired upper mean >= t, before normalization."""
    z,w=excess(a,b,t,True)
    if z<0:return None
    return (boundary(a,b,t,len(w),True),boundary(a,b,t,len(w),False))
def matching(a,b):
    # Oracle. dp[r,q] where q indicates usage of the compulsory residual slot.
    j=b.index(min(b))
    dp={(0,0):0}
    for i,(x,y) in enumerate(zip(a,b)):
        nxt=dp.copy()
        for (r,q),v in dp.items():
            if i!=j:nxt[r+1,q]=max(nxt.get((r+1,q),v+y-x),v+y-x)
            if not q:nxt[r,1]=max(nxt.get((r,1),v-x),v-x)
        dp=nxt
    return [b[j]+dp[k-1,1] for k in range(1,len(a)+1)]
