from prep import *
setup()
import eval_main as em,eval_metric as metric,eval_utils as eu,eval_const as ec
import pandas as pd,random,gzip,subprocess,io
from decimal import Decimal as D
out=Path('../outputs/F03_A')
end='APFDc_uniqueBug'
methods=['QTF','ML_fall']
def source(t):return E/'eval_outcome/d_nofilter/activemq'/(t+'.csv.zip')
def worker(x,t):
 em.NSEEDS=1
 args=(P,x['pr_name'],1,'single')
 result=em.eval_tcp_on_build(P,t,*args[1:],0,filters=[],save_ordered_tests=True,use_ordered_tests=False)[0]
 assert list(result)==['seed_0']
 tests=eu.load_ordered_tests(*args,t,0)
 path=Path(ec.orderedtestdir)/stage(x)/(t+'_0.json.gz')
 saved=json.load(gzip.open(path))
 assert saved==[vars(y) for y in tests]
 df=pd.read_csv(cls(x))
 h=pd.read_csv(feat(x)/'historical.csv').set_index('testclass').last_duration.to_dict()
 rng=random.Random(10)
 probs=json.load(gzip.open(ev/'ml_data'/P/'prediction'/k(x)/'stage_single/ml_fall_0.json.gz'))
 keys={}
 for r in df.itertuples():
  n=r.testclass
  priority=h[n]+1e-6 if t=='QTF' else 1/(min(1,max(0,probs[n]))+1e-6)
  keys[n]=(priority,rng.uniform(0,1))
 assert [y.name for y in tests]==sorted(keys,key=keys.get)
 assert all((y.prio_score,y.tie_score)==keys[y.name] for y in tests)
 assert len(tests)==len(df)==len(keys)
 assert {y.name:(y.outcome,y.duration,y.last_outcome) for y in tests}=={r.testclass:(r.outcome,r.duration+.001,r.last_outcome) for r in df.itertuples()}
 raw=metric.compute_metrics(tests,set(),set())[end]
 costs=[y.duration for y in tests]
 fails=[i for i,y in enumerate(tests) if y.outcome]
 assert raw==result['seed_0'][end]==sum(sum(costs[i:])-costs[i]/2 for i in fails)/(len(fails)*sum(costs))
 with zipfile.ZipFile(source(t)) as zz:
  rows0=list(csv.DictReader(io.StringIO(zz.read(t+'.csv').decode('utf-8-sig'))))
 ref=[(i,r[end]) for i,r in enumerate(rows0,2) if tuple(r[j] for j in ['project','tcp','pr_name','build_id','stage_id','seed'])==(P,t,x['pr_name'],'1','single','seed_0')]
 assert len(ref)==1
 line,pub=ref[0]
 got=D(str(round(raw,3)))
 delta=got-D(pub)
 dest=out/'orders'/k(x)/path.name
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
 record=dict(project=P,pr=x['pr_name'],build=1,stage='single',dataset='d_nofilter',seed='seed_0',tcp=t,endpoint=end,csv_line=line,published=pub,raw=raw,rounded=f'{got:.3f}',delta=f'{delta:.3f}',status='PASS' if not delta else 'FAIL_REPLAY',order_sha256=sha(path))
 print(json.dumps(record))
 (R/(k(x)+t+'.json')).write_text(json.dumps(record))
if len(sys.argv)>1:
 worker(pilot[int(sys.argv[1])],sys.argv[2]);sys.exit()
out.mkdir()
last={};cohort=[]
assert em.filter_builds(pd.read_csv(A/'metadata/dataset_filter.csv').query("project=='activemq' and pr_name in @targets and build_id==1 and stage_id=='single'"),[]).shape[0]==3
assert [float(x['build_timestamp']) for x in ds]==sorted(float(x['build_timestamp']) for x in ds)
for i,x in enumerate(ds):
 df=pd.read_csv(cls(x));hist=pd.read_csv(feat(x)/'historical.csv')
 assert df.testclass.is_unique and hist.testclass.is_unique and set(hist.testclass)==set(df.testclass)
 assert df.outcome.isin([0,1]).all() and df.duration.between(0,1e8).all()
 assert all(r.last_outcome==last.get(r.testclass,(0,0))[1] for r in df.itertuples())
 assert all(r.last_duration==last.get(r.testclass,(0,0))[0] for r in hist.itertuples())
 if x in pilot:
  sec=sum(D(str(d)) for d in df.duration)
  assert sec==D(x['test_suite_duration_s']).quantize(D('.001'))
  assert (df.outcome!=df.last_outcome).sum()==int(x['num_trans_class'])
  cohort.append(dict(project=P,pr=x['pr_name'],build=1,stage='single',dataset='d_nofilter',seed='seed_0',split='test',timestamp=x['build_timestamp'],prior_builds=i,seen=sum(n in last for n in df.testclass),classes=len(df),passes=int((df.outcome==0).sum()),failures=int(df.outcome.sum()),transitions=x['num_trans_class'],seconds=str(sec),adjusted=str(sec+len(df)*D('.001'))))
 last.update({r.testclass:(r.duration,r.outcome) for r in df.itertuples()})
write(out/'cohort.csv',cohort)
records=[]
for i,x in enumerate(pilot):
 for t in methods:
  subprocess.run([sys.executable,'-B',__file__,str(i),t],check=True)
  records.append(json.loads((R/(k(x)+t+'.json')).read_bytes()))
  write(out/'metrics.csv',records)
print('PASS' if all(r['status']=='PASS' for r in records) else 'FAIL_REPLAY')
