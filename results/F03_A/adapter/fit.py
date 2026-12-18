from prep import *
setup()
import pandas as pd,eval_const as ec,extract_ml_data as ml
import math,gzip
def pred(x):return ev/'ml_data'/P/'prediction'/k(x)/'stage_single/ml_fall_0.json.gz'
model=ev/'ml_data'/P/'model/scale_reg_fall_seed0.pkl'
if __name__=='__main__':
 assert not model.exists() and not any(pred(x).exists() for x in pilot)
 assert set(map(k,train)).isdisjoint(map(k,pilot))
 assert sha(ev/'ml_data/activemq/training_builds.csv')==sha(M/'training_builds.csv')
 assert len(train)==155 and len(ds)==167
 ec.ML_FEATURE_SETS={'fall':ec.ML_FEATURE_SETS['fall']}
 assert 'outcome' not in ec.ML_FEATURE_SETS['fall']
 ml.N_SEEDS=1
 ml.get_ml_dataset(P)
 for x in ds:
  t=pd.read_csv(cls(x))
  m=pd.read_csv(feat(x)/'ml.csv')
  assert t.testclass.is_unique and t.testclass.equals(m.testclass) and m.outcome.equals(t.outcome) and not m.isna().any().any(),k(x)
  assert (t.outcome==1).sum()==int(x['num_fail_class']) and (t.outcome==0).sum()==int(x['num_pass_class']),k(x)
 ml.get_ml_training_dataset(P)
 td=pd.read_csv(ev/'ml_data/activemq/training_data.csv')
 assert len(td)==sum(int(x['num_pass_class'])+int(x['num_fail_class']) for x in train)
 print('TRAIN',len(td))
 ml.train_ml_model(P,scale=True)
 for x in pilot:
  ml.predict_prob_helper(P,x['pr_name'],1,'single')
  probs=json.load(gzip.open(pred(x)))
  assert set(probs)==set(pd.read_csv(cls(x)).testclass) and all(map(math.isfinite,probs.values()))
 print('PREDICTIONS READY')
