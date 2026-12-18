import csv,sys,json,statistics
from pathlib import Path
from fractions import Fraction as F
src,R,O=map(Path,sys.argv[1:])
sys.path.insert(0,str(R/'code'))
from linear import excess
assert __debug__
rows=list(csv.DictReader((O/'abb_independent.csv').open()))
idx={(r['source'],r['cycle'],r['pair']):r for r in rows}
out=[]
for path in sorted((src/'inputs').glob('*.jsonl')):
 for line in path.read_text().splitlines():
  c,label,m,D,x,y,z=json.loads(line)
  if not z['material_possible']:continue
  r=idx[path.stem,str(c),label]
  a,b=(y,x) if F(z['single'])>0 else (x,y)
  j=b.index(min(b))
  seq=[j]+sorted((i for i in range(m) if i!=j),key=lambda i:(a[i]-b[i],i))
  for suffix,t in [('',0),('_002',D)]:
   exact=int(r['r'+suffix])
   def good(n):
    def co(v):return [min(v[i] for i in seq[:n+1])*50]+[50*v[i] for i in seq[n+1:]]
    return excess(co(a),co(b),t)<0
   assert not good(exact-1)
   g=exact if good(exact) else exact+1
   assert g<=m-1 and good(g)
   if not suffix:assert g==int(r['greedy_r'])
   out.append(dict(source=path.stem,cycle=c,pair=label,margin='0.02' if t else '0',min_edges=exact,anchor_edges=g,uniform_pair_fraction=str(F(int(r['sufficient'+suffix]),int(r['pairs']))),universal_vertices=int(r['any_partner'+suffix])))
with (O/'baselines.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for variant in ['all','first']:
 for tau in ['0','0.02']:
  d=[r for r in out if r['pair']=='duration-ml-APFDc' and r['source'].endswith('_'+variant) and tau==r['margin']]
  print(variant,tau,len(d),sum(r['anchor_edges'] for r in d),sum(r['min_edges'] for r in d),sum(r['anchor_edges']>r['min_edges'] for r in d))
