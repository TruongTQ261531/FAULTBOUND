from pathlib import Path as P
import json,csv,sys,itertools,hashlib
from fractions import Fraction as F
from faultbound import bounds
from support import matching,support
from lrts_pair import load,unique,tie_range
from linear import interval
O=P(sys.argv[1]);root=P(sys.argv[2])
pilot=json.loads((O/'pilot.json').read_bytes())
assert not pilot['excluded']
src='F03-A local QTF vs ML_fall refit155'
stages=[];coverage=[];witness={};ties={};curves=[];ablation=[]
def row(pr):return dict(source=src,project='activemq',pr='PR-'+pr,build=1,stage='single',seed=0,variant='d_nofilter')
def table(name,rows):
 with (O/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dump(n,d):(O/(n+'.json')).write_text(json.dumps(dict(source=src,results=d),indent=2))
def who(l,h):return 'QTF' if l>0 else 'ML_fall refit' if h<0 else 'tie' if l==h==0 else 'ambiguous'
for pr,r in pilot['matched'].items():
 base=root/'activemq'/('PR-'+pr+'_build1')/'stage_single'
 m=r['failed']
 ties[pr]={};witness[pr]={}
 orders=[]
 for i,method in enumerate(['QTF','ML_fall']):
  data,h=load(base/(method+'_0.json.gz'));orders.append(data)
  assert h==r['sha256'][i]
  groups=[list(g) for _,g in itertools.groupby(data,key=lambda r:r['prio_score'])]
  low,high=tie_range(data)
  ref=F(r['published_QTF' if not i else 'published_ML'])
  ties[pr][method]=dict(published=str(float(ref)),observed=str(unique(data)),low=str(low),high=str(high),decimal=[float(low),float(high)],tied_groups=sum(len(g)>1 for g in groups),fail_in_ties=sum(sum(x['outcome'] for x in g) for g in groups if len(g)>1),max_group=max(map(len,groups)),ruled_out_at_3dp=(ref+F(1,2000)<low or ref-F(1,2000)>high))
 coverage.append(dict(**row(pr),n=r['n'],passed=r['n']-m,failed=m,eligible=True,excluded_reason='',F03_A='FAIL_REPLAY',QTF_SHA256=r['sha256'][0],ML_SHA256=r['sha256'][1]))
 for metric in ['APFDc','APFD']:
  ob=r[metric];a=ob['left'];b=ob['right'];D=ob['denominator']
  v=bounds(a,b)
  lo,hi=map(F,[ob['low'],ob['high']])
  assert interval(a,b)==(lo*D,hi*D)
  top=matching(a,b);bot=matching(b,a)
  one=F(ob['single']);u=F(ob['unique']);assert one*u>0
  pos=one>0
  ks=ob['material_k']
  support_k=support(b,a,F(D,50)) if pos else support(a,b,F(D,50))
  assert ks==([] if support_k is None else list(range(support_k[0],support_k[1]+1)))
  for k in range(1,m+1):
   l,h=[q/D for q in v.at(k)]
   assert l==F(-bot[k-1],D*k) and h==F(top[k-1],D*k)
   curves.append(dict(**row(pr),metric=metric,k=k,low=str(l),high=str(h),low_decimal=float(l),high_decimal=float(h),winner=who(l,h),material=k in ks))
  l2,h2=[q/D for q in v.at(2)]
  w2=who(l2,h2);wg=who(lo,hi)
  risk=-lo if pos else hi;two=-l2 if pos else h2
  ablation.append(dict(**row(pr),metric=metric,analysis='post_hoc',global_signed_margin=float(risk),k2_signed_margin=float(two),signed_gap=float(risk-two),positive_risk_gap=float(max(0,risk)-max(0,two)),global_hit=bool(ks),k2_hit=2 in ks,k2_winner=w2,false_certainty=w2!='ambiguous' and w2!=wg,low_loss=float(l2-lo),high_loss=float(hi-h2)))
  stage=dict(**row(pr),metric=metric,n=r['n'],m=m,low=float(lo),high=float(hi),winner=wg,same_endpoint_sign=ob['agree'],min_k_002=min(ks,default=''),all_k_002=' '.join(map(str,ks)))
  for label,k in [('1',1),('2',2),('3',3),('m',m)]:
   for j,d in enumerate(['low','high']):stage['k'+label+'_'+d]=float(v.at(k)[j]/D) if k<=m else ''
  stages.append(stage)
  witness[pr][metric]={}
  for side,groups,val in zip(['low','high'],ob['witnesses'],[lo,hi]):
   blocks=[[r['failure_index'][i] for i in g] for g in groups]
   witness[pr][metric][side]=dict(delta=str(val),k=len(groups),blocks=blocks)
table('per_stage',stages);table('all_k',curves);table('coverage',coverage);table('ablation',ablation)
dump('tie_diagnostics',ties);dump('witnesses',witness)
