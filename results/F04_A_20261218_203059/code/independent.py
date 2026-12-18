"""Independent verification with F03-R, not importing minimum.py. Python 3.11."""
import csv,json,sys,statistics,hashlib,math
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
assert __debug__
src,R,O=map(Path,sys.argv[1:])
sys.path.insert(0,str(R/'code'))
from faultbound import upper_curve
from links import link_values
def table(n,rs):
 with (O/n).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n):return json.loads(n.read_bytes())
def scaled(a,b,group=()):
 if not group:return list(a),list(b)
 s=set(group)
 assert len(group)==len(s) and s<=set(range(len(a)))
 return tuple([min(v[i] for i in group)]+[x for i,x in enumerate(v) if i not in s] for v in (a,b))
def maxdiff(a,b,D,cluster=()):
 return max(e.value for e in upper_curve(*scaled(a,b,cluster)).extrema)/D
def smaller_possible(a,b,t,cost):
 # Cost one less -> component size cost. Packing requires it to include an a-minimizer.
 # Enumerate all choices for its y-minimizer. Fill the rest with largest positive
 # gains among eligible indices. Directly test the original residual via F03-R.
 if cost<1:return False
 u=a.index(min(a));y=[x-t for x in b]
 order=sorted(range(len(a)),key=lambda i:max(0,y[i]-a[i]),reverse=True)
 for q in range(len(a)):
  if y[q]>y[u]:continue
  g=[u] if u==q else [u,q]
  if len(g)>cost:continue
  for i in order:
   if len(g)==cost:break
   if i!=q and i!=u and y[i]>=y[q]:g.append(i)
  if len(g)!=cost:continue
  aa,bb=scaled(a,y,g)
  j=bb.index(min(bb))
  gains=[max(0,r-l) if i!=j else 0 for i,(l,r) in enumerate(zip(aa,bb))]
  if bb[j]+sum(gains)<min(l+v for l,v in zip(aa,gains)):return True
 return False
def check(a,b,D,g,r,level):
 assert r==max(0,len(g)-1)
 v=maxdiff(a,b,D,g)
 assert v<F(level,50) and not smaller_possible([x*50 for x in a],[x*50 for x in b],level*D,r)
 return str(v)
def graph(a,b,D,level):
 deg=[0]*len(a)
 for i,j,h in link_values([x*50 for x in a],[x*50 for x in b],D*level):
  if h<0:deg[i]+=1;deg[j]+=1
 return deg
res={}
for n in ['verify.json','bridge.txt','counts.json','certificates.jsonl','summary.csv']:
 old=src/'results'/n;new=O/n if n in ['verify.json','bridge.txt'] else O/'rerun'/n
 same=old.read_text()==new.read_text()
 assert same,n
 res[n]=dict(equal_after_newline_normalization=same,reference_sha256=digest(old),windows_sha256=digest(new))
assert read(O/'f03r_recheck.json')==read(R/'independent.json')
certs=[json.loads(line) for line in (O/'rerun/certificates.jsonl').read_text().splitlines()]
idx={(r['source'],r['cycle'],r['pair']):r for r in certs}
assert len(idx)==len(certs)
rows=[];checked=0;eligible=0
for p in sorted((src/'inputs').glob('*.jsonl')):
 for line in p.read_text().splitlines():
  cycle,label,m,D,x,y,z=json.loads(line);checked+=1
  assert len(x)==len(y)==m
  s=min(y)-min(x);u=sum(y)-sum(x)
  assert F(s,D)==F(z['single']) and F(u,m*D)==F(z['unique']) and (s*u>0)==z['agree']
  a,b=(y,x) if s>0 else (x,y)
  inc=maxdiff(a,b,D)
  assert (s*u>0 and inc>=F(1,50))==z['material_possible']
  if not z['material_possible']:continue
  r=idx.pop((p.stem,cycle,label))
  assert r['winner']==('A' if s>0 else 'B')
  vals=[check(a,b,D,r[g],r[c],l) for l,g,c in [(0,'whole_component','r'),(1,'component_002','r_002')]]
  deg=graph(a,b,D,0);dg=graph(a,b,D,1)
  assert deg==r['degrees'] and sum(deg)//2==r['sufficient_pairs'] and dg.count(m-1)==r['universal_002'] and deg.count(m-1)==r['universal']
  assert r['r_002']<=r['r']<=r['greedy_r']<=r['r']+1
  anchor=b.index(min(b))
  seq=[anchor]+sorted((i for i in range(m) if i!=anchor),key=lambda i:(a[i]-b[i],i))
  g=r['greedy_r']
  assert maxdiff(a,b,D,seq[:g+1])<0<=maxdiff(a,b,D,seq[:g])
  rows.append(dict(source=p.stem,cycle=cycle,pair=label,m=m,r=r['r'],r_002=r['r_002'],greedy_r=g,original_max=str(inc),after_strict=vals[0],after_002=vals[1],pairs=r['pairs'],sufficient=sum(deg)//2,sufficient_002=sum(dg)//2,any_partner=deg.count(m-1),any_partner_002=dg.count(m-1),one_less_infeasible_both=True))
assert not idx and checked==5196
table('abb_independent.csv',rows)
main=[]
for variant in ['all','first']:
 for org in ['paintcontrol','iofrol','both']:
  group=[r for r in rows if r['pair']=='duration-ml-APFDc' and r['source'].endswith('_'+variant) and (org=='both' or r['source'].startswith(org))]
  for lev in ['', '_002']:
   rr=[r['r'+lev] for r in group]
   main.append(dict(source='ABB duration-ml APFDc',project=org,variant=variant,bound='challenger < '+('0.02' if lev else '0'),n=len(rr),one=rr.count(1),two=rr.count(2),more=sum(k>2 for k in rr),median=statistics.median(rr),maximum=max(rr),any_partner=sum(bool(r['any_partner'+lev]) for r in group),mean_pair_fraction=statistics.mean(r['sufficient'+lev]/r['pairs'] for r in group),pooled_pair_fraction=sum(r['sufficient'+lev] for r in group)/sum(r['pairs'] for r in group),exact_total=sum(rr),greedy_total=sum(r['greedy_r'] for r in group) if not lev else '',greedy_worse=sum(r['greedy_r']>r['r'] for r in group) if not lev else ''))
table('primary.csv',main)
print(json.dumps(dict(source='F04-A ABB from F03-R',matched_files=res,checked=checked,eligible=len(rows),witnesses=2*len(rows),small_m_le_7=sum(r['m']<=7 for r in rows),pair_tests_both=sum(r['pairs']*2 for r in rows),errors=0),indent=2))
