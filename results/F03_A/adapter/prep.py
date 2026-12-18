from common import *
R=Path('pilot').resolve()
ev=R/'evaluation'
def stage(x):return Path(P)/k(x)/'stage_single'
def cls(x):return R/'processed_test_result'/stage(x)/'test_class.csv.zip'
def feat(x):return ev/'tcp_features'/stage(x)
def setup():
 sys.path[:0]=[str(ev),str(R)]
def write(p,d):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
if __name__=='__main__':
 R.mkdir()
 for p in [*E.glob('*.py'),A/'const.py',A/'extract_test_result.py',*M.glob('*.csv')]:
  dest=R/p.relative_to(A);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 write(R/'metadata/dataset.csv',ds)
 write(R/'metadata/dataset_init.csv',rows(A/'metadata/dataset_init.csv')[:len(ds)])
 setup()
 import extract_test_result as ex,extract_hist_features as hf
 for x in ds:
  p=R/'testdata'/report(x);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(report(x)))
  ex.extract_test_method_results_from_rawfile(P,x['pr_name'],int(x['build_id']))
  ex.extract_test_class_results_from_csv(P,x['pr_name'],int(x['build_id']))
 ex.amend_last_outcome(P)
 hf.build_historical_data(P)
 print('READY')
