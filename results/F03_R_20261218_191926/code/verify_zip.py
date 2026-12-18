"""Read finished ZIP or directory independently. Standard library only, no solver imports."""
import sys,hashlib,zipfile,json,gzip,csv,io
from fractions import Fraction as F
from pathlib import Path as P
from collections import Counter
from itertools import groupby,permutations,product
assert __debug__
src=P(sys.argv[1]);old=P(sys.argv[2])
if src.is_dir():read=lambda n:(src/n).read_bytes()
else:
 z=zipfile.ZipFile(src)
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 read=z.read
 entries=read('SHA256SUMS').decode().splitlines()
 assert {l.split('  ',1)[1] for l in entries}==set(z.namelist())-{'SHA256SUMS'}
 for line in entries:
  h,n=line.split('  ',1);assert hashlib.sha256(read(n)).hexdigest()==h
def obj(n):return json.loads(read(n+'.json'))
def table(n):return list(csv.DictReader(io.StringIO(read(n+'.csv').decode())))
def parts(xs):
 if not xs:yield [];return
 x,*rest=xs
 for g in parts(rest):
  yield [[x]]+g
  for j in range(len(g)):yield g[:j]+[[x]+g[j]]+g[j+1:]
def score(rows,blocks,cost):
 # direct suffix sums and first detection ranks, without coordinate transform
 lookup={n:i for i,g in enumerate(blocks) for n in g}
 seen=set();left=total=sum((r['duration'] if cost else 1) for r in rows);credit=0
 for r in rows:
  d=r['duration'] if cost else 1
  if r['outcome']:
   ix=lookup[r['name']]
   if ix not in seen:credit+=2*left-d;seen.add(ix)
  left-=d
 assert len(seen)==len(blocks)
 return F(credit,2*total*len(seen))
def maximum(a,b):
 # Enumerate every residual representative. No prefix/swap or threshold search.
 j=b.index(min(b));ans=[None]*len(a)
 for q in range(len(a)):
  u=b[j]-a[q]
  extra=sorted([y-x for i,(x,y) in enumerate(zip(a,b)) if i not in (q,j)],reverse=True)
  for i,d in enumerate([0]+extra):
   u+=d;v=F(u,i+1)
   if ans[i] is None or ans[i]<v:ans[i]=v
 return ans
pilot=obj('pilot');ww=obj('witnesses')['results']
assert set(pilot['matched'])=={'1010','1012','1013'} and pilot['excluded']=={}
assert len(table('coverage'))==3 and len(table('per_stage'))==6
out={};count=links=0;maxerr=F(0)
linktable=table('links')
for pr,r in pilot['matched'].items():
 ids=r['failure_index'];m=len(ids)
 orig=[]
 for i,name in enumerate(['QTF','ML_fall']):
  buf=(old/'orders'/('PR-'+pr+'_build1')/(name+'_0.json.gz')).read_bytes()
  assert hashlib.sha256(buf).hexdigest()==r['sha256'][i]
  rows=json.loads(gzip.decompress(buf),parse_float=F)
  assert len(rows)==len({x['name'] for x in rows})==r['n']
  assert Counter(x['name'] for x in rows if x['outcome'])==Counter(ids)
  orig.append(rows)
 for metric in ['APFDc','APFD']:
  cost=metric=='APFDc';rec=r[metric]
  def diff(g):return score(orig[0],g,cost)-score(orig[1],g,cost)
  for side in ['low','high']:
   cert=ww[pr][metric][side];g=cert['blocks']
   assert all(g) and Counter(n for group in g for n in group)==Counter(ids)
   assert diff(g)==F(cert['delta'])==F(rec[side]);count+=1
  def coord(rowset,ms):
   spent=0;v={}
   for j,x in enumerate(rowset,1):
    dur=round(x['duration']*1000) if ms else x['duration']
    if x['outcome']:v[x['name']]=2*spent+dur if cost else j
    spent+=dur
   return [F(v[n],2*spent if cost else len(rowset)) for n in ids]
  a,b=[coord(rows,False) for rows in orig]
  assert [[F(v,rec['denominator']) for v in rec[key]] for key in ['left','right']]==[a,b]
  curve=list(zip([-x for x in maximum(b,a)],maximum(a,b)))
  ca=[(F(x['low']),F(x['high'])) for x in table('all_k') if x['pr']=='PR-'+pr and x['metric']==metric]
  assert curve==ca and min(t[0] for t in ca)==F(rec['low']) and max(t[1] for t in ca)==F(rec['high'])
  pos=curve[0][0]>0
  def hits(v):return [k for k,(l,h) in enumerate(v,1) if (-l if pos else h)>=F(1,50)]
  assert hits(curve)==rec['material_k']
  ar,br=[coord(rows,True) for rows in orig]
  alt=list(zip([-x for x in maximum(br,ar)],maximum(ar,br)))
  assert hits(alt)==hits(curve)
  maxerr=max(maxerr,max(abs(u-v) for pair,pair2 in zip(curve,alt) for u,v in zip(pair,pair2)))
  if m<4:
   groups=list(parts(ids));assert len(groups)=={2:2,3:5}[m]
   for k,(l,h) in enumerate(curve,1):
    vals=[diff(g) for g in groups if len(g)==k]
    assert (min(vals),max(vals))==(l,h)
  for row in linktable:
   if row['PR']!=pr or row['metric']!=metric:continue
   i,j=int(row['i']),int(row['h'])
   def joined(v):return [min(v[i],v[j])]+[w for p,w in enumerate(v) if p!=i and p!=j]
   x,y=(joined(b),joined(a)) if pos else (joined(a),joined(b))
   vals=maximum(x,y)
   t=F(0) if row['criterion']=='>0' else F(1,50)
   assert max(vals)==F(row['opposite_margin'])
   assert max(k*(v-t)*rec['denominator'] for k,v in enumerate(vals,1))==F(row['H'])
   links+=1
  out[pr+metric]=dict(checked_k=m,partitions={2:2,3:5}.get(m,'not enumerated'),material_k=hits(curve))
assert count==12 and links==628
print(json.dumps(dict(source='F03-A local QTF vs ML_fall refit155',result='verified',witnesses=count,link_rows=links,ms_max_abs_difference=float(maxerr),cases=out),indent=2))
