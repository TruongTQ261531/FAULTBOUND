"""Direct ActiveMQ audit. F03-R V4 uses rational maxima over k after contraction."""
from pathlib import Path
import json,csv,sys,itertools,statistics,math
from fractions import Fraction as F
R,O=map(Path,sys.argv[1:])
sys.path.insert(0,str(R/'code'))
from faultbound import upper_curve
assert __debug__
def table(n,rs):
 with (O/n).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
p=json.loads((R/'pilot.json').read_bytes())
q=json.loads((O/'pilot.json').read_bytes())
links=list(csv.DictReader((R/'links.csv').open()))
assert not p['excluded'] and set(p['matched'])==set(q)=={'1010','1012','1013'}
out=[];summary=[]
for pr,v in p['matched'].items():
 d=v['APFDc'];ids=v['failure_index'];m=len(ids);D=d['denominator']
 win='QTF' if F(d['single'])>0 else 'ML_refit'
 a,b=(d['right'],d['left']) if win=='QTF' else (d['left'],d['right'])
 def maximum(group):
  def collapse(x):return [min(x[i] for i in group)]+[v for i,v in enumerate(x) if i not in group] if group else x
  return max(e.value for e in upper_curve(collapse(a),collapse(b)).extrema)/D
 assert win==q[pr]['endpoint_winner']
 before=maximum([])
 for regime,threshold in [('strict_winner',F(0)),('exclude_002_reversal',F(1,50))]:
  trial=q[pr][regime]
  deg=[0]*m
  for i,j in itertools.combinations(range(m),2):
   score=maximum([i,j])
   rec,=[r for r in links if r['PR']==pr and r['metric']=='APFDc' and r['criterion']==('>=0.02' if threshold else '>0') and (int(r['i']),int(r['h']))==(i,j)]
   assert score==F(rec['opposite_margin'])
   ok=score<threshold
   if ok:deg[i]+=1;deg[j]+=1
   out.append(dict(source='ActiveMQ QTF vs ML_fall refit155 single seed_0 d_nofilter',pr=pr,build=1,metric='APFDc',goal=regime,i=i,j=j,name_i=ids[i],name_j=ids[j],max_challenger=str(score),sufficient=ok))
  assert deg==trial['degrees']
  k=trial['minimum_equalities'];cert=[ids.index(n) for n in trial['candidate_component']]
  assert maximum(cert)<threshold and k==max(0,len(cert)-1)
  assert k==(0 if before<threshold else 1 if max(deg) else -1)
  assert trial['any_partner']==[ids[i] for i,f in enumerate(deg) if f==m-1 and k>0]
  anchor=b.index(min(b));seq=[anchor]+sorted((i for i in range(m) if i!=anchor),key=lambda i:(a[i]-b[i],i))
  greedy=next(c for c in range(m) if maximum(seq[:c+1])<threshold)
  summary.append(dict(source='F03-A local QTF vs ML_fall refit155',pr=pr,build=1,stage='single',seed='seed_0',variant='d_nofilter',metric='APFDc',m=m,goal=regime,winner=win,min_links=k,greedy_links=greedy,already_safe=k==0,sufficient_pairs=sum(deg)//2,pairs=m*(m-1)//2,uniform_fraction=sum(deg)/(m*(m-1)),before=float(before),after=float(maximum(cert)),universal_if_needed='|'.join(trial['any_partner'])))
table('activemq_pairs.csv',out);table('activemq.csv',summary)
assert len(out)==314
tie=list(csv.DictReader((R/'ties_by_k.csv').open()))
def ext(w):
 t,=[r for r in tie if r['pr']=='1012' and r['metric']=='APFDc' and r['k_or_fixed_witness']==w]
 return F(t['low']),F(t['high'])
assert ext('w0')[1]<=-F(1,50) and ext('joined17')[0]>0
assert sorted(p['matched']['1012']['APFDc']['witnesses'][0],key=len)==[[17],list(range(17))]
assert all(r['sufficient']==(17 in (r['i'],r['j'])) for r in out if r['pr']=='1012')
print(json.dumps(dict(source='F03-R tie envelopes and fixed order, APFDc',checked_pairs_both_levels=len(out),PR1012_fixed_witness_worst=str(ext('w0')[1]),PR1012_join17_min=str(ext('joined17')[0]),robust_minimum=1,all_seventeen_robust=True),indent=2))
bench=json.loads((O/'bench.json').read_bytes())
table('benchmark.csv',[dict(source='ABB duration-ml APFDc' if name=='ABB_146' else 'synthetic',suite=name,method=method,median_ms=val['median_ms'],p95_nearest_rank_ms=max(val['samples_ms']),samples=len(val['samples_ms'])) for name,results in bench['by_suite'].items() for method,val in results.items()])
