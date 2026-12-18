from pathlib import Path
from fractions import Fraction as F
from linear import interval,upper
from faultbound import bounds
from support import support
import json,sys,statistics,random,time,platform,csv
O=Path(sys.argv[1])
data=json.loads((O/'pilot.json').read_bytes())
origin='ActiveMQ single seed_0 d_nofilter QTF vs ML_fall refit155'
def scan(a,b):
 # V4 prefix/swap with integer cross-products, discarding all intermediate outputs.
 j=b.index(min(b))
 order=sorted(((y-x,x,y) for i,(x,y) in enumerate(zip(a,b)) if i!=j),reverse=True)
 tail=[a[j]]
 for d,x,y in reversed(order):tail.append(min(tail[-1],x))
 num=b[j]-tail.pop();den=1
 total=b[j];B=None
 for i,(d,x,y) in enumerate(order,2):
  total+=d
  B=y if B is None else min(B,y)
  z=total-tail.pop()
  if i<=len(order):z=max(z,total+order[i-1][0]-B)
  if z*den>num*i:num,den=z,i
 return F(num,den)
def pair(fn,a,b):return -fn(b,a),fn(a,b)
def fixed2(a,b):
 j=b.index(min(b))
 q=a.index(min(a))
 second=min(x for i,x in enumerate(a) if i!=q)
 return F(b[j]+max(y-x-(second if i==q else a[q]) for i,(x,y) in enumerate(zip(a,b)) if i!=j),2)
rng=random.Random(736)
results=[]
for pr,r in data['matched'].items():
 for metric in ['APFDc','APFD']:
  obj=r[metric];a,b,D=[obj[k] for k in ['left','right','denominator']]
  v=bounds(a,b);sign=1 if F(obj['single'])>0 else -1
  funcs={'linear':lambda:interval(a,b),'presort':lambda:pair(lambda u,v:upper(u,v,presort=True),a,b),'sort_scan':lambda:pair(scan,a,b),'V4_all_k':lambda:bounds(a,b),'fixed2':lambda:pair(fixed2,a,b),'support_002':lambda:support(b,a,F(D,50)) if sign==1 else support(a,b,F(D,50))}
  expected={k:v.global_interval() for k in funcs}
  h=obj['material_k'];expected.update(V4_all_k=v,fixed2=v.at(2),support_002=(h[0],h[-1]) if h else None)
  for name,f in funcs.items():
   for _ in range(30):assert f()==expected[name]
  times={k:[] for k in funcs}
  for j in range(101):
   names=list(funcs);rng.shuffle(names)
   for name in names:
    f=funcs[name];start=time.perf_counter_ns()
    for i in range(80):z=f()
    times[name].append((time.perf_counter_ns()-start)/80000)
    assert z==expected[name]
  for name,t in times.items():
   results.append(dict(source=origin,PR=pr,build=1,metric=metric,n=r['n'],m=r['failed'],denominator_bits=D.bit_length(),algorithm=name,median_us=statistics.median(t),p95_us=sorted(t)[95],batches_us=t))
json.dump(dict(cpu='AMD Ryzen 5 7235HS 4C/8T',python=sys.version,platform=platform.platform(),timer='perf_counter_ns',warmup=30,batches=101,calls_per_batch=80,randomization_seed=736,data=results),open(O/'benchmark.json','w'))
with (O/'benchmark.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(results[0])[:-1],extrasaction='ignore');w.writeheader();w.writerows(results)
