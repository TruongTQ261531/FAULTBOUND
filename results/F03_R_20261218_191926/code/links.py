"""For each possible must-link, return exact penalized optimum after contraction."""
from itertools import combinations
def link_values(a,b,t):
    j=min(range(len(a)),key=b.__getitem__)
    gains=[0 if i==j else max(0,y-x-t) for i,(x,y) in enumerate(zip(a,b))]
    residual=[x+g for x,g in zip(a,gains)]
    first=[]
    for i,p in enumerate(residual):
        first=sorted(first+[(p,i)])[:3]
    base=b[j]-t+sum(gains)
    for i,h in combinations(range(len(a)),2):
        x=min(a[i],a[h]);y=min(b[i],b[h])
        g=0 if j in (i,h) else max(0,y-x-t)
        penalty=min([x+g]+[p for p,r in first if r!=i and r!=h])
        yield i,h,base-gains[i]-gains[h]+g-penalty
def contract(x,i,h):
    return [v for j,v in enumerate(x) if j not in (i,h)]+[min(x[i],x[h])]
if __name__=='__main__':
 from fractions import Fraction as F
 from support import matching
 from pathlib import Path
 import json,sys,csv,random
 from linear import upper
 O=Path(sys.argv[1])
 pilot=json.loads((O/'pilot.json').read_bytes())
 rec=[];summary=[];tests=0
 def checked(a,b,t):
    global tests
    for i,h,z in link_values(a,b,t):
        x=contract(a,i,h);y=contract(b,i,h)
        nums=matching(x,y)
        assert z==max(n-k*t for k,n in enumerate(nums,1))
        tests+=1
        yield i,h,z,x,y
 for pr,r in pilot['matched'].items():
  for metric in ['APFDc','APFD']:
   ob=r[metric];a,b,D=ob['left'],ob['right'],ob['denominator']
   assert ob['agree']
   if F(ob['single'])>0:a,b=b,a
   ids=r['failure_index']
   for threshold in [F(0),F(1,50)]:
    allow=set();possible=0;best=[None]*len(ids)
    for i,h,z,x,y in checked(a,b,D*threshold):
     can=z>=0 if threshold else z>0
     margin=upper(x,y)/D
     assert can==(margin>=threshold if threshold else margin>0)
     for p in [i,h]:best[p]=margin if best[p] is None else max(best[p],margin)
     if can:allow.update([i,h]);possible+=1
     rec.append(dict(source='F03-A QTF vs ML_fall refit155 post hoc',PR=pr,build=1,stage='single',seed=0,dataset='d_nofilter',metric=metric,criterion='>=0.02' if threshold else '>0',i=i,h=h,compatible=can,H=str(z),opposite_margin=str(margin)))
    global_possible=upper(a,b)>=threshold*D if threshold else upper(a,b)>0
    forced=[i for i in range(len(ids)) if i not in allow] if global_possible else None
    summary.append(dict(PR=pr,metric=metric,criterion='>=0.02' if threshold else '>0',global_possible=global_possible,compatible_links=possible,all_links=len(ids)*(len(ids)-1)//2,necessary_singletons=forced,best_opposite_if_joined=list(map(str,best))))
 rng=random.Random(3486)
 for n in range(2,13):
  for _ in range(12):
   a,b=([rng.randrange(-6,7) for i in range(n)] for _ in range(2))
   list(checked(a,b,F(rng.randrange(-6,7),3)))
 with (O/'links.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rec[0]));w.writeheader();w.writerows(rec)
 (O/'links.json').write_text(json.dumps(dict(source='F03-A QTF vs ML_fall refit155 post hoc, indices from pilot.json',checks=tests,results=summary),indent=2))
 print(tests)
 for s in summary:
  if s['global_possible']:print(s['PR'],s['metric'],s['criterion'],s['compatible_links'],s['necessary_singletons'],[float(F(s['best_opposite_if_joined'][i])) for i in s['necessary_singletons']])
