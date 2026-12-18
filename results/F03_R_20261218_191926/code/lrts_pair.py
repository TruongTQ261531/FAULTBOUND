"""Standalone sidecar for LRTS-All refitted orders. Does not replace historical replay."""
import argparse,gzip,json,hashlib,sys
from pathlib import Path
from fractions import Fraction as F
from itertools import groupby
from math import lcm
from linear import certificate

# stage -> (test classes, failed classes, QTF published, ML published, ML reported refit)
PILOT={'1010':(874,2,'0.427','0.933','0.937'),'1012':(874,18,'0.941','0.805','0.639'),
       '1013':(875,3,'0.563','0.986','0.961')}
def require(ok,msg):
    if not ok: raise ValueError(msg)

def load(path):
    data=path.read_bytes()
    rows=json.loads(gzip.decompress(data),parse_float=F,
                    parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite')))
    return rows,hashlib.sha256(data).hexdigest()
def validate(rows):
    require(isinstance(rows,list) and rows,'missing suite')
    u={}
    for r in rows:
        n,d,y=r['name'],r['duration'],r['outcome']
        require(isinstance(n,str) and n.strip() and n not in u,'duplicate/empty name')
        require(type(y) is int and y in (0,1) and type(d) in (int,F) and d>=0,'bad verdict/cost')
        prev=r.get('last_outcome')
        require(prev is None or type(prev) is int and prev in (0,1),'bad previous verdict')
        u[n]=(d,y,prev)
    require(sum(y for d,y,_ in u.values())>0 and sum(d for d,y,_ in u.values())>0,'undefined APFDc')
    if any('prio_score' in r for r in rows):
        p=[r['prio_score'] for r in rows]
        require(all(type(v) in (int,F) for v in p) and p==sorted(p),'invalid or unsorted priorities')
    return u
def coords(rows,scale=1):
    work=0
    out={}
    for k,r in enumerate(rows,1):
        d=r['duration']*scale
        if r['outcome']:out[r['name']]=(k,2*work+d)
        work+=d
    return out,2*work
def unique(rows):
    pos,D=coords(rows)
    return 1-F(sum(v[1] for v in pos.values()),D*len(pos))
def tie_range(rows):
    # For a fixed score block, pass rows follow failures in the best order.
    # Among failures shortest first minimizes sum of midpoint costs.
    if 'prio_score' not in rows[0]:return None
    best,worst=[],[]
    for _,g in groupby(rows,key=lambda r:r['prio_score']):
        order=sorted(g,key=lambda r:(-r['outcome'],r['duration']))
        best.extend(order)
        worst.extend(reversed(order))
    return unique(worst),unique(best)
def pair(a,b):
    u=validate(a)
    require(u==validate(b),'unmatched identity/verdict/duration')
    scale=lcm(*(F(d).denominator for d,_,_ in u.values()))
    x,D=coords(a,scale)
    y,_=coords(b,scale)
    ids=list(x)  # preserve failing IDs in QTF order
    report=dict(n=len(u),failed=len(ids),failure_index=ids,scale=scale)
    for j,(metric,den) in enumerate([('APFD',len(a)),('APFDc',int(D))]):
        left,right=([int(v[i][j]) for i in ids] for v in (x,y))
        report[metric]=dict(left=left,right=right,denominator=den,**certificate(left,right,den))
    return report
def run(root):
    result={'status':'DEVELOPMENT_ONLY','variant':'LRTS-All','comparison':'QTF minus ML_fall refit',
            'seed':0,'stage':'single','matched':{},'excluded':{}}
    for pr,(n,m,qp,mp,mr) in PILOT.items():
        try:
            paths=[]
            for method in ['QTF','ML_fall']:
                suffix=f'activemq/PR-{pr}_build1/stage_single/{method}_0.json.gz'
                found=[p for p in root.rglob(method+'_0.json.gz') if p.as_posix().endswith('/'+suffix) or p.as_posix()==suffix]
                require(len(found)==1,f'expected one {suffix}, got {len(found)}')
                paths.append(found[0])
            (a,h1),(b,h2)=map(load,paths)
            report=pair(a,b)
            require((report['n'],report['failed'])==(n,m),'pilot counts disagree')
            qa,mb=unique(a),unique(b)
            # The caller supplies an authenticated local manifest in production.
            manifest=root/'bindings.json'
            if manifest.exists():
                entries=json.loads(manifest.read_bytes())
                for method,fit,h in [('QTF','local-history',h1),('ML_fall','refit155',h2)]:
                    key=['activemq','PR-'+pr,1,'single',0,'d_nofilter',method,fit]
                    matches=[e for e in entries if e['key']==key]
                    require(len(matches)==1 and matches[0]['sha256']==h==matches[0]['normalized_sha256'],'binding mismatch')
                require(all(type(r.get('last_outcome')) is int for r in a+b),'history missing')
            report['provenance']='bound F03-A local QTF vs ML_fall refit155' if manifest.exists() else 'unverified diagnostic'
            report['local_reference_3dp']=[qp,mr]
            report['local_consistency']=[round(float(v),3)==round(float(F(w)),3) for v,w in [(qa,qp),(mb,mr)]]
            report['observed_QTF']=str(qa)
            report['sha256']=[h1,h2]
            report['refit_APFDc_uniqueBug']=str(mb)
            report['published_ML']=mp
            report['published_QTF']=qp
            report['refit_matches_published_at_3dp']=round(float(mb),3)==float(mp)
            tr=tie_range(b)
            if tr:
                report['tie_only_unique_range']=list(map(str,tr))
                report['tie_alone_ruled_out']=(F(mp)+F(1,2000)<tr[0] or F(mp)-F(1,2000)>tr[1])
            result['matched'][pr]=report
        except (ValueError,KeyError,OSError,TypeError,EOFError,ZeroDivisionError) as e:
            result['excluded'][pr]=str(e)
    result['coverage']=f"{len(result['matched'])}/3"
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path,help='directory containing exported prioritized_tests subtree')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    require((args.root/'bindings.json').is_file(),'run provenance first')
    result=run(args.root.resolve())
    with args.out.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(result['coverage'],result['excluded'])
    sys.exit(2 if result['excluded'] else 0)
