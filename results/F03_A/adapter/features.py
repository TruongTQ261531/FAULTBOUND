from prep import *
setup()
import extract_change_features as cf,extract_test_file_occ_hist_features as occ
import pandas as pd
from rapidfuzz.distance.Levenshtein import distance
ci=json.loads((ev/'change_info/activemq.json').read_bytes())
assert len(ci)==len(ds)
original=cf.edit_distance
for i,x in enumerate(ds):
 tests=pd.read_csv(cls(x)).testclass.tolist()
 files=ci[k(x)]['changed_files']
 if files:
  a,b=tests[0].lower(),files[0].lower()
  assert original(a,b)==distance(a,b)
 cf.edit_distance=distance
 maps=[{} for j in range(3)]
 for t in tests:
  for f in files:
   for m,v in zip(maps,cf.get_distances(P,1,1,t,f)[2:]):m.setdefault(t,{})[f]=v
 cf.extract_change_based_features_per_build(P,i,x['pr_name'],int(x['build_id']),ci,*maps)
occ.build_test_file_hist_occurance_matrix(P)
print('FEATURES READY')
