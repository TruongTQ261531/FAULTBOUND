"""Minimum positive equality certificate for a strict paired APFD(c) threshold.
All inputs must be plain integers. Pass scaled coordinates for rational margins.
Return None if impossible, () if no evidence is needed, else the merged members.
"""
class Top:
    """Maintain a multiset of positive gains with sum and count Fenwick trees."""
    def __init__(self,vals):
        self.v=sorted({x for x in vals if x>0},reverse=True)
        self.idx={x:i+1 for i,x in enumerate(self.v)}
        self.s=[0]*(len(self.v)+1)
        self.n=self.s.copy()
    def put(self,x):
        if x<=0:return
        i=self.idx[x]
        while i<len(self.s):
            self.s[i]+=x
            self.n[i]+=1
            i+=i&-i
    def exceed(self,limit):
        if limit<0:return 0
        j=total=count=0
        for bit in reversed(range(len(self.v).bit_length())):
            nxt=j+(1<<bit)
            if nxt<len(self.s) and total+self.s[nxt]<=limit:
                total+=self.s[nxt]
                count+=self.n[nxt]
                j=nxt
        if j==len(self.v):return None
        return count+(limit-total)//self.v[j]+1

def setup(a,b,t):
    if not a or len(a)!=len(b) or type(t)!=int or any(type(x)!=int for row in (a,b) for x in row):
        raise ValueError('aligned integer coordinates and threshold required')
    # absorb the threshold into b
    y=[v-t for v in b]
    g=[max(0,v-x) for x,v in zip(a,y)]
    C=min(max(x,v) for x,v in zip(a,y))
    return y,g,C,min(y)-min(a)+sum(g)

def minimum(a,b,t=0):
    y,g,C,base=setup(a,b,t)
    if min(y)>=min(a):return None
    if sum(g)+min(y)-C<0:return ()
    order=sorted(range(len(a)),key=lambda i:(y[i],i))
    tree=Top(g)
    best=len(a)
    pivot=None
    for p in reversed(range(len(a))):
        i=order[p]
        r=tree.exceed(base-g[i]+max(0,y[i]-C))
        if r is not None and r<best:
            best,pivot=r,p
        tree.put(g[i])
    if pivot is None or not best:raise ArithmeticError('bad pivot')
    suffix=sorted(order[pivot+1:],key=lambda i:(-g[i],i))
    return (order[pivot],*suffix[:best])

def all_pairs(a,b,t=0):
    """Return degrees in the graph of individually sufficient equality links."""
    y,g,C,base=setup(a,b,t)
    order=sorted(range(len(a)),key=y.__getitem__)
    total=min(y)+sum(g)
    deg=[0]*len(a)
    for k,i in enumerate(order):
        prior=total-g[i]
        for j in order[k+1:]:
            aa=min(a[i],a[j])
            new=prior-g[j]+max(0,y[i]-aa)-min(C,max(aa,y[i]))
            if new<0:
                deg[i]+=1
                deg[j]+=1
    return deg

def contract(a,b,cluster):
    if not cluster:return a,b
    s=set(cluster)
    if len(s)!=len(cluster) or min(s)<0 or max(s)>=len(a):raise ValueError('invalid certificate')
    return tuple([min(v[i] for i in s)]+[x for i,x in enumerate(v) if i not in s] for v in (a,b))

def residual(a,b,t=0):
    """Separate anchor form of the F03 threshold test."""
    j=min(range(len(b)),key=b.__getitem__)
    x=b[j]-t
    least=a[j]
    for i in range(len(b)):
        if i!=j:
            delta=max(0,b[i]-a[i]-t)
            x+=delta
            least=min(least,a[i]+delta)
    return x-least

def slow(a,b,t=0):
    """Reference star search using a fresh threshold check, no Fenwick tree."""
    if residual(a,b,t)<0:return ()
    order=sorted(range(len(a)),key=lambda i:(b[i],i))
    best=None
    for p,i in enumerate(order):
        rest=sorted(order[p+1:],key=lambda j:(-max(0,b[j]-a[j]-t),j))
        lo,hi=1,len(rest)
        while lo<=hi:
            mid=(lo+hi)//2
            candidate=(i,*rest[:mid])
            if residual(*contract(a,b,candidate),t)<0:
                if best is None or len(candidate)<len(best):best=candidate
                hi=mid-1
            else:lo=mid+1
    return best

def cost(cert):
    return None if cert is None else max(0,len(cert)-1)

def select(v,k):
    # Deterministic order statistic, groups of five. Constant-size base case.
    while len(v)>40:
        med=[sorted(v[i:i+5])[2] for i in range(0,len(v)-4,5)]
        p=select(med,len(med)//2)
        low=[x for x in v if x<p]
        if k<len(low):
            v=low
        else:
            high=[x for x in v if x>p]
            if k<len(v)-len(high):return p
            k-=len(v)-len(high)
            v=high
    return sorted(v)[k]

def shortest_prefix(g,limit):
    """Indices of the shortest prefix of highest gains summing strictly above limit."""
    active=[i for i,x in enumerate(g) if x>0]
    chosen=[]
    while active:
        p=select([g[i] for i in active],len(active)//2)
        big=[i for i in active if g[i]>p]
        s=sum(g[i] for i in big)
        if s>limit:
            active=big
            continue
        chosen.extend(big)
        limit-=s
        eq=[i for i in active if g[i]==p]
        if p*len(eq)>limit:
            chosen.extend(eq[:limit//p+1])
            return chosen
        chosen.extend(eq)
        limit-=p*len(eq)
        active=[i for i in active if g[i]<p]
    raise ArithmeticError('infeasible prefix')

def linear_minimum(a,b,t=0):
    y,g,C,base=setup(a,b,t)
    j=min(range(len(a)),key=y.__getitem__)
    if y[j]>=min(a):return None
    if sum(g)+y[j]-C<0:return ()
    # sum(g) > base >= 0, anchor contributes zero.
    P=shortest_prefix(g,base)
    h=[max(0,v-C) for v in y]
    S=sum(g[i] for i in P)
    if S-min(h[i] for i in P)>base:return tuple(P)
    chosen=[False]*len(a)
    for i in P:chosen[i]=True
    z=min(P,key=g.__getitem__)
    q=max((i for i in range(len(a)) if not chosen[i]),key=lambda i:g[i]-h[i])
    if S-g[z]+g[q]-h[q]>base:
        return tuple(q if i==z else i for i in P)
    return tuple(P+[j])
