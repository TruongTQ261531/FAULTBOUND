import json,random,statistics,time,sys,platform
from pathlib import Path
import minimum as core
from minimum import minimum,linear_minimum,slow,cost,residual,contract
def sorted_prefix(g,limit):
    chosen=[]
    for i in sorted(range(len(g)),key=g.__getitem__,reverse=True):
        chosen.append(i)
        limit-=g[i]
        if limit<0:return chosen
    raise ArithmeticError
def run(path):
    population=[]
    for p in sorted(path.glob('*_all.jsonl')):
        for line in p.read_text().splitlines():
            c,n,m,d,x,y,z=json.loads(line)
            if n=='duration-ml-APFDc' and z['material_possible']:
                from fractions import Fraction
                population.append((y,x) if Fraction(z['single'])>0 else (x,y))
    rng=random.Random(20261218)
    suites={'ABB_146':population}
    for m in [18,1000,10000,100000]:
        # A strict loss at k=1 for the challenger and many possible positive terms.
        a=list(range(2,2*m+2,2))
        b=[0]+list(range(3,2*m+1,2))
        rng.shuffle(a)
        rng.shuffle(b)
        suites[str(m)]=[(a,b)]
    ret={}
    original=core.shortest_prefix
    for label,rows in suites.items():
        times={}
        expected=None
        for name,fn in [('linear',linear_minimum),('sort',linear_minimum),('fenwick',minimum)]:
            core.shortest_prefix=sorted_prefix if name=='sort' else original
            certs=[fn(a,b) for a,b in rows]
            costs=[cost(s) for s in certs]
            if expected is not None and expected!=costs:raise ArithmeticError
            expected=costs
            for (a,b),s in zip(rows,certs):
                if s is None or residual(*contract(a,b,s))>=0:raise ArithmeticError
            bench=[]
            reps=101 if label=='18' else 1
            for _ in range(9):
                start=time.perf_counter_ns()
                for repeat in range(reps):
                    for a,b in rows:fn(a,b)
                bench.append((time.perf_counter_ns()-start)/(1e6*reps))
            times[name]=dict(median_ms=statistics.median(bench),samples_ms=bench)
        ret[label]=times
    print(json.dumps(dict(python=platform.python_version(),os=platform.platform(),by_suite=ret),indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
