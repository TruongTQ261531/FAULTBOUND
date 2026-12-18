import unittest,itertools,random,json
from fractions import Fraction as F
from f04b.core import State,bounds,upper,violated,value,midpoint,winner
from f04b.tree import Tree,assignments,score
from f04b.policy import residual

def oracle(a,b,D,state):
    idx={x:i for i,g in enumerate(state.groups) for x in g}
    valid=[]
    for z in assignments(len(a)):
        if any(len({z[i] for i in g})!=1 for g in state.groups):continue
        if any(z[state.groups[i][0]]==z[state.groups[j][0]] for i,j in state.neg):continue
        valid.append(score(a,b,z)/D)
    return min(valid),max(valid),len(valid)

def states(n):
    for z in assignments(n):
        groups=tuple(tuple(i for i,x in enumerate(z) if x==g) for g in range(max(z)+1))
        edges=list(itertools.combinations(range(len(groups)),2))
        for mask in range(1<<len(edges)):
            yield State(groups,frozenset(e for i,e in enumerate(edges) if mask>>i&1))

class Test(unittest.TestCase):
    def check(self,a,b,s,D=21):
        x,y=s.contract(a),s.contract(b)
        l,u,pl,ph,ok=bounds(x,y,D,s.neg)
        p,q,k=oracle(a,b,D,s)
        self.assertEqual((p,q,True),(l,u,ok))
        for w,t in [(pl,l),(ph,u)]:
            self.assertFalse(violated(w,s.neg))
            self.assertEqual(sorted(sum(w,())),list(range(len(x))))
            self.assertEqual(F(value(x,y,w),D*len(w)),t)
        self.assertEqual(bounds(y,x,D,s.neg)[:2],(-u,-l))
        ll,uu,*_,tight=bounds(x,y,D,s.neg,3)
        self.assertTrue(ll<=l<=u<=uu and (not tight or (ll,uu)==(l,u)))
        if winner(ll,uu):self.assertEqual(winner(ll,uu),winner(p,q))
        for t in [p,q,F(0),F(1,50)]:
            self.assertEqual((l>t,u<t),(p>t,q<t))
        return k
    def test_enumerate(self):
        count=worlds=0
        for n in range(1,6):
            for s in states(n):
                for a,b in [([3,0,0,2,9][:n],[1,1,0,9,3][:n]),(list(range(n)),list(range(n))[::-1])]:
                    worlds+=self.check(a,b,s);count+=1
        print('closed-state/coordinate checks, compatible worlds',count,worlds)
    def test_stress(self):
        rng=random.Random(40427)
        for _ in range(320):
            n=rng.randrange(2,8)
            a,b=[[rng.choice((0,1,5,rng.randrange(10**32))) for i in range(n)] for _ in range(2)]
            s=State.new(n)
            prev=bounds(a,b,10**32)
            for step in range(rng.randrange(1,n+1)):
                opts=[s.query(i,j) for i,j in itertools.combinations(range(len(s.groups)),2) if s.query(i,j)]
                if not opts:break
                s=s.step(rng.choice(opts),rng.choice(('DIFFERENT','SAME','UNKNOWN')))
                cur=bounds(s.contract(a),s.contract(b),10**32,s.neg)
                self.assertTrue(prev[0]<=cur[0]<=cur[1]<=prev[1]);prev=cur
            self.check(a,b,s,10**32)
            perm=rng.sample(range(n),n)
            mapped=State(tuple(tuple(perm.index(i) for i in g) for g in s.groups),s.neg)
            self.assertEqual(mapped.contract([a[i] for i in perm]),s.contract(a))
            self.assertEqual(mapped.contract([b[i] for i in perm]),s.contract(b))
            for x,y in [(a,b),(b,a)]:
                h,f=residual(x,y)
                for i,j in itertools.combinations(range(n),2):
                    t=State.new(n).step((i,j),'SAME')
                    self.assertEqual(h-f(i,j),residual(t.contract(x),t.contract(y))[0])
        for _ in range(200):
            n=rng.randint(9,50)
            a,b=[[rng.randint(0,200) for i in range(n)] for _ in range(2)]
            neg=set(rng.sample(list(itertools.combinations(range(7),2)),4))
            self.assertEqual(upper(a,b,neg)[0],upper(a,b,neg,trim=False)[0])
        print('320 random trajectories + 200 trimmed vs full checks')
    def test_logical(self):
        s=State.new(4).step((1,2),'SAME').step((2,3),'DIFFERENT')
        with self.assertRaises(ValueError):s.step((1,3),'SAME')
        with self.assertRaises(ValueError):s.step((1,2),'DIFFERENT')
        self.assertIsNone(s.query(1,2))
        self.assertIsNone(s.step((0,3),'UNKNOWN').query(0,2))
        self.assertEqual(midpoint([0,1,2],{0:0,1:0,2:10**80},[0,1]),((0,0),2*10**80))
        with self.assertRaises(ValueError):midpoint([0],{0:0},[0])
        self.assertEqual(winner(0,1),0)
        self.assertEqual(winner(-1,0),0)
    def test_tree(self):
        for n in range(2,6):
            t=Tree(list(range(n)),list(reversed(range(n))))
            for mode in ['expected','worst']:
                def visit(m):
                    v,p=t.solve(m,mode)
                    if p is None:
                        self.assertEqual(sum(x>0 for x in t.counts(m)),1)
                        return 0
                    x=m&t.masks[p]
                    a,b=visit(x),visit(m^x)
                    self.assertEqual(v,(a+b+m.bit_count() if mode=='expected' else 1+max(a,b)))
                    return v
                visit(t.all)
