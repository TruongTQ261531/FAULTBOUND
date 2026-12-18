import csv,hashlib,json,sys,time,statistics
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
from minimum import *
from verify import check
def record(row,source):
    cycle,label,m,D,x,y,z=row
    if F(z['single'])>0: a,b=y,x
    else:a,b=x,y
    def test(margin):
        t=D*margin
        aa=[v*50 for v in a]
        bb=[v*50 for v in b]
        cert=linear_minimum(aa,bb,t)
        if cost(cert)!=cost(minimum(aa,bb,t)):raise ArithmeticError("Fenwick disagreement")
        if not cert or residual(*contract(aa,bb,cert),t)>=0:raise ArithmeticError('certificate')
        if m<=7:check(aa,bb,t)
        ds=all_pairs(aa,bb,t)
        if (cost(cert)==1)!=(max(ds)>0):raise ArithmeticError('degrees')
        return cert,ds
    cert,ds=test(0)
    cert2,ds2=test(1)
    g=[v-u for u,v in zip(a,b)]
    j=min(range(m),key=b.__getitem__)
    order=[j]+sorted((i for i in range(m) if i!=j),key=lambda i:(-g[i],i))
    lo,hi=1,m-1
    while lo<hi:
        mid=(lo+hi)//2
        if residual(*contract(a,b,order[:mid+1]))<0:hi=mid
        else:lo=mid+1
    if lo-cost(cert) not in (0,1) or residual(*contract(a,b,order[:lo+1]))>=0:raise ArithmeticError('greedy')
    # Sufficient alone? Test every possible partner for each candidate.
    return dict(source=source,cycle=cycle,pair=label,m=m,winner='A' if F(z['single'])>0 else 'B',
                r=cost(cert),r_002=cost(cert2),sufficient_pairs=sum(ds)//2,pairs=m*(m-1)//2,
                universal=sum(i==m-1 for i in ds),universal_002=sum(i==m-1 for i in ds2),
                greedy_r=lo,whole_component=list(cert),component_002=list(cert2),degrees=ds)
def summarize(rr):
    return dict(n=len(rr),r_1=sum(r['r']==1 for r in rr),r_2=sum(r['r']==2 for r in rr),
                r_gt2=sum(r['r']>2 for r in rr),median_r=statistics.median(r['r'] for r in rr) if rr else None,
                max_r=max((r['r'] for r in rr),default=None),any_partner=sum(bool(r['universal']) for r in rr),
                r1_002=sum(r['r_002']==1 for r in rr),any_partner_002=sum(bool(r['universal_002']) for r in rr),
                mean_fraction_pairs=round(statistics.mean(r['sufficient_pairs']/r['pairs'] for r in rr),6) if rr else None,
                greedy_worse=sum(r['greedy_r']>r['r'] for r in rr),
                greedy_hits_1=sum(r['greedy_r']==1 for r in rr),
                small_oracle=sum(r['m']<=7 for r in rr),
                links_saved=sum(r['greedy_r']-r['r'] for r in rr))
def run(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    allrows=[]
    summary={}
    for path in sorted(folder.glob('*.jsonl')):
        source=path.stem
        if hashlib.sha256(path.read_bytes()).hexdigest()!=PINS[path.name]:raise ValueError('pin')
        s=summary[source]={}
        for line in path.read_text().splitlines():
            row=json.loads(line)
            c,label,m,D,x,y,z=row
            entry=s.setdefault(label,dict(total=0,agree=0))
            entry['total']+=1
            entry['agree']+=int(z['agree'])
            if z['material_possible']:
                allrows.append(record(row,source))
        for label,entry in s.items():
            entry.update(summarize([r for r in allrows if r['pair']==label and r['source']==source]))
        print(source,s['duration-ml-APFDc'],flush=True)
    if len(summary)!=4:raise ValueError('missing cohort')
    (out/'counts.json').write_text(json.dumps(summary,indent=2))
    (out/'certificates.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in allrows))
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source','pair']+list(next(iter(summary.values()))['duration-ml-APFDc']))
        for src,pairs in summary.items():
            for pair,counts in pairs.items():w.writerow([src,pair]+list(counts.values()))
    for typ in ('all','first'):
        rs=[r for r in allrows if r['source'].endswith(typ) and r['pair']=='duration-ml-APFDc']
        print(typ,summarize(rs))
PINS={p.split('/')[-1]:h for h,p in [l.split() for l in (Path(__file__).parent/'input_hashes.txt').read_text().splitlines()]}
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
