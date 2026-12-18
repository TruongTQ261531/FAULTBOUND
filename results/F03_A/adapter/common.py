import csv,zipfile,hashlib,json,sys,shutil,os
from pathlib import Path
A=Path('lrts/artifact')
E=A/'evaluation'
M=E/'ml_data/activemq'
P='activemq'
targets=['PR-1010','PR-1012','PR-1013']
def rows(p):return [x for x in csv.DictReader(p.open(encoding='utf8')) if x['project']==P]
def k(x):return x['pr_name']+'_build'+x['build_id']
def report(x):return 'activemq/PR/'+x['pr_name']+'/testReport_build'+x['build_id']+'.json.zip'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ds=rows(A/'metadata/dataset.csv')
train=rows(M/'training_builds.csv')
test=rows(M/'testing_builds.csv')
assert list(map(k,train+test))==list(map(k,ds))
pilot=[x for x in test if x['pr_name'] in targets and x['build_id']=='1']
assert [x['pr_name'] for x in pilot]==targets
pilot=[x for x in ds if k(x) in set(map(k,pilot))]; ds=ds[:ds.index(pilot[-1])+1]
assert all(x['stage_id']=='single' for x in ds) and len(set(map(k,ds)))==len(ds)
assert list(map(k,ds))==list(map(k,rows(A/'metadata/dataset_init.csv')[:len(ds)]))
z=zipfile.ZipFile('D:/App/activemq.zip')
assert all(z.namelist().count(report(x))==1 for x in ds)
if __name__=='__main__':
 print(len(ds),len(train),len(test),len(set(x['build_timestamp'] for x in ds)))
 print([k(x) for x in ds[-8:]])
 print(sha(Path('D:/App/activemq.zip')))
 for f in Path('F02/pinned/artifact').rglob('*.py'):assert sha(f)==sha(A/f.relative_to('F02/pinned/artifact'))
