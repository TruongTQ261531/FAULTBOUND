from pathlib import Path as P
import sys,itertools as it,json,csv
from lrts_pair import load
from faultbound import bounds,value
from fractions import Fraction as F
O=P(sys.argv[1]);root=P(sys.argv[2])
pilot=json.loads((O/'pilot.json').read_bytes())
from links import contract
rows=[];details={}
def variants(data,ids,early,scale):
 # First/last failure subset within each tied priority. All permutations of that subset.
 cost=rank=0;choices=[]
 for _,g in it.groupby(data,key=lambda t:t['prio_score']):
  g=list(g);f=[t for t in g if t['outcome']];p=[t for t in g if not t['outcome']]
  work=sum(int(t['duration']*scale) for t in p)
  if f:
   variants=[]
   for order in it.permutations(f):
    u=cost+(0 if early else work);j=rank+(0 if early else len(p));v={}
    for t in order:
     d=int(t['duration']*scale);j+=1;v[t['name']]=(2*u+d,j);u+=d
    variants.append(v)
   choices.append(variants)
  cost+=sum(int(t['duration']*scale) for t in g);rank+=len(g)
 for parts in it.product(*choices):
  flat={n:v for part in parts for n,v in part.items()}
  yield tuple([flat[n][j] for n in ids] for j in range(2))
for pr,r in pilot['matched'].items():
 base=root/'activemq'/('PR-'+pr+'_build1')/'stage_single'
 orders=[load(base/(name+'_0.json.gz'))[0] for name in ['QTF','ML_fall']]
 m=r['failed'];ids=r['failure_index'];res={}
 for side in [0,1]:
  # lower A-B: delay failed A, advance failed B. Reverse for upper.
  for a,b in it.product(*(variants(t,ids,bool(side^j),r['scale']) for j,t in enumerate(orders))):
   for i,metric in enumerate(['APFDc','APFD']):
    ob=r[metric];D=ob['denominator']
    v=bounds(a[i],b[i])
    for k in range(1,m+1):
     res.setdefault((metric,k,side),[]).append(v.at(k)[side]/D)
    if pr=='1012' and metric=='APFDc':
     for partner in range(17):
      ax=contract(a[i],partner,17)
      by=contract(b[i],partner,17)
      res.setdefault((metric,'joined17',side),[]).append(bounds(ax,by).global_interval()[side]/D)
    for num,w in enumerate(ob['witnesses']):
     res.setdefault((metric,'w'+str(num),side),[]).append(value(a[i],b[i],w)/D)
 for metric in ['APFDc','APFD']:
  for k in list(range(1,m+1))+['w0','w1']+(['joined17'] if pr=='1012' and metric=='APFDc' else []):
   low=min(res[metric,k,0]);high=max(res[metric,k,1])
   rows.append(dict(source='F03-A QTF vs ML_fall refit155, diagnostic only',pr=pr,build=1,stage='single',dataset='d_nofilter',seed=0,metric=metric,k_or_fixed_witness=k,per_side=len(res[metric,k,0]),low=str(low),high=str(high),lo=float(low),hi=float(high)))
with (O/'ties_by_k.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
