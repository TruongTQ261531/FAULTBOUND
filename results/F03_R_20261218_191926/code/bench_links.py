from pathlib import Path as P
from linear import excess
from links import link_values,contract
from fractions import Fraction as F
import itertools as it,sys,json,time,random,statistics,csv
from lrts_pair import pair
O=P(sys.argv[1])
pilot=json.loads((O/'pilot.json').read_bytes())
src='F03-A QTF vs ML_fall refit155 post hoc'
rows=[]
for pr,r in pilot['matched'].items():
 for metric in ['APFDc','APFD']:
  d=r[metric];a,b=d['left'],d['right']
  if F(d['single'])>0:a,b=b,a
  t=F(d['denominator'],50)
  def oracle():
   return [(i,h,excess(contract(a,i,h),contract(b,i,h),t)) for i,h in it.combinations(range(len(a)),2)]
  def fast():return list(link_values(a,b,t))
  expected=oracle()
  assert fast()==expected
  rng=random.Random(4265)
  measurements={'contract_scan':[],'cached':[]}
  for i in range(111):
   funcs=[('contract_scan',oracle),('cached',fast)]
   rng.shuffle(funcs)
   for name,f in funcs:
    now=time.perf_counter_ns();got=f();dt=time.perf_counter_ns()-now
    assert got==expected
    if i>=10:measurements[name].append(dt/1000)
  for name,times in measurements.items():
   rows.append(dict(source=src,pr=pr,build=1,stage='single',seed=0,variant='d_nofilter',metric=metric,m=len(a),pairs=len(expected),algorithm=name,median_us=statistics.median(times),p95_us=sorted(times)[95],us=times))
(O/'link_timing.json').write_text(json.dumps(rows,indent=2))
with (O/'link_timing.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0])[:-1],extrasaction='ignore');w.writeheader();w.writerows(rows)
