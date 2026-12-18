from pathlib import Path as P
import hashlib,sys,shutil,gzip,json,zipfile,csv,io,random,subprocess
from decimal import Decimal as D
W=P(sys.argv[1]).resolve()
O=P(sys.argv[2]); root=P(sys.argv[3])
A=W.parent/'outputs/F03_A'; R=W/'pilot'; E=R/'evaluation'; L=W/'lrts'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):return list(csv.DictReader(p.read_text(encoding='utf8').splitlines()))
def key(r):return r['pr_name']+'_build'+r['build_id']
def dump(p,v):p.write_text(json.dumps(v,indent=2))
def require(t):
 if not t: raise ValueError('invalid provenance')
assert __debug__
M=json.loads((A/'manifest.json').read_bytes())
assert M['commit']==subprocess.check_output(['git','-C',str(L),'rev-parse','HEAD']).decode().strip()=='2c1b68e9b1d4ec6c4f304869e36af2e3168da889'
assert sha(P('D:/App/activemq.zip'))==M['activemq_sha256']
for line in (A/'SHA256SUMS').read_text().splitlines():
 h,n=line.split();require(sha(A/n)==h)
for n,h in M['sha256'].items():require(sha((W if n.startswith('lrts/') else R)/n)==h)
for n,h in M['changes_sha256'].items():require(sha(R/n.split('/',1)[1])==h)
builds=M['builds']
tr=E/'ml_data/activemq/training_builds.csv'
assert sha(tr)==sha(L/'artifact/evaluation/ml_data/activemq/training_builds.csv')
train=csvrows(tr)
data=[x for x in csvrows(L/'artifact/metadata/dataset.csv') if x['project']=='activemq'][:167]
assert all(x['stage_id']=='single' and x['project']=='activemq' for x in train+data)
assert list(map(key,train))==list(map(key,data[:155]))==[x['key'] for x in builds if x['role']=='train']
assert len(train)==len(set(map(key,train)))==155 and [x['key'] for x in builds]==list(map(key,data))
assert len(set(map(key,data)))==167 and all(float(x['build_timestamp'])<float(y['build_timestamp']) for x,y in zip(data,data[1:]))
metrics=csvrows(A/'metrics.csv');co=csvrows(A/'cohort.csv')
last={};maps=[];targets=['PR-1010','PR-1012','PR-1013']
for i,x in enumerate(builds):
 for n,h in x['sha256'].items():require(sha(R/n)==h)
 k=x['key'];base=P('activemq')/k/'stage_single'
 with zipfile.ZipFile(R/'processed_test_result'/base/'test_class.csv.zip') as z:
  t=list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())))
 h=csvrows(E/'tcp_features'/base/'historical.csv')
 history={r['testclass']:float(r['last_duration']) for r in h}
 actual={r['testclass']:(float(r['duration']),int(r['outcome']),int(r['last_outcome'])) for r in t}
 assert len(actual)==len(t)==len(history)==len(h) and actual.keys()==history.keys()
 for name,(d,v,y) in actual.items():
  assert (history[name],y)==last.get(name,(0,0)) and d>=0 and v in (0,1)
 if x['role']=='pilot':
  pr=k.split('_')[0]
  assert pr in targets and k==pr+'_build1' and i>=155
  c,=[r for r in co if r['pr']==pr]
  assert i==int(c['prior_builds']) and len(t)==int(c['classes']) and sum(v for d,v,y in actual.values())==int(c['failures'])
  total=sum(D(r['duration']) for r in t)
  assert total==D(c['seconds']) and total+D('.001')*len(t)==D(c['adjusted'])
  prob=json.load(gzip.open(E/'ml_data/activemq/prediction'/k/'stage_single/ml_fall_0.json.gz'))
  assert prob.keys()==actual.keys()
  for method,src in [('QTF','local-history'),('ML_fall','refit155')]:
   row,=[r for r in metrics if (r['project'],r['pr'],r['build'],r['stage'],r['seed'],r['dataset'],r['tcp'])==('activemq',pr,'1','single','seed_0','d_nofilter',method)]
   f=A/'orders'/k/(method+'_0.json.gz')
   assert sha(f)==row['order_sha256']==sha(E/'prioritized_tests'/base/f.name)
   rows=json.load(gzip.open(f));rng=random.Random(10)
   keys={n:((history[n]+1e-6 if method=='QTF' else 1/(min(1,max(0,prob[n]))+1e-6)),rng.random()) for n in actual}
   assert [r['name'] for r in rows]==sorted(keys,key=keys.get)
   for r in rows:
    n=r['name']; d,v,y=actual[n]
    assert (r['duration'],r['outcome'],r['last_outcome'])==(d+.001,v,y)
    assert (r['prio_score'],r['tie_score'])==keys[n]
   cost=[r['duration'] for r in rows]
   fail=[j for j,r in enumerate(rows) if r['outcome']]
   score=sum(sum(cost[j:])-cost[j]/2 for j in fail)/(len(fail)*sum(cost))
   assert score==float(row['raw']) and round(score,3)==float(row['rounded'])
   dst=root/base/f.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dst)
   assert sha(dst)==sha(f)
   maps.append(dict(key=['activemq',pr,1,'single',0,'d_nofilter',method,src],source=f.relative_to(A).as_posix(),normalized=dst.relative_to(root).as_posix(),sha256=sha(f),normalized_sha256=sha(dst),raw=score,published=row['published'],replay=row['status'],history=sha(E/'tcp_features'/base/'historical.csv'),classes=len(t)))
 last.update({n:(d,v) for n,(d,v,y) in actual.items()})
assert len(maps)==6 and len({tuple(m['key']) for m in maps})==6
dump(root/'bindings.json',maps)
dump(O/'provenance.json',dict(source='F03-A local QTF vs ML_fall refit155',commit=M['commit'],manifest_sha256=sha(A/'manifest.json'),train_sha256=sha(tr),training_keys=list(map(key,train)),builds_checked=len(builds),train_rows=M['training_rows'],offset_seconds='0.001 once, same float addition as LRTS',orders=maps))
print('OK',len(maps),len(train),len(builds))
