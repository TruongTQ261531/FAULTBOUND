"""Post-hoc strongest simple challenger. Reuses stored exact paired coordinates."""
from fractions import Fraction as Q
import json,sys
from pathlib import Path
from faultbound import bounds
def evaluate(path):
    cases=[]
    for row in path.read_text().splitlines():
        c,name,m,d,x,y,p=json.loads(row)
        if name!='duration-ml-APFDc' or not p['agree'] or m<2:continue
        v=bounds(x,y)
        pos=Q(p['single'])>0
        def margin(k):
            lo,hi=v.at(k)
            return (-lo if pos else hi)/d
        global_margin=max(map(margin,range(1,m+1)))
        k2=margin(2)
        if global_margin<k2:raise ArithmeticError
        cases.append((c,m,global_margin,k2,p['material_k']))
    t=Q(1,50)
    return dict(eligible_agree_m_ge_2=len(cases),global_hits=sum(g>=t for _,_,g,_,_ in cases),
          k2_hits=sum(h>=t for _,_,_,h,_ in cases),
          gap_ge_002=sum(g-h>=t for _,_,g,h,_ in cases),
          missed=[dict(cycle=c,m=m,global_margin=str(g),k2_margin=str(h),attaining_threshold_k=ks)
                 for c,m,g,h,ks in cases if g>=t>h])
if __name__=='__main__':
    print(json.dumps({p.stem:evaluate(p) for p in sorted(Path(sys.argv[1]).glob('*.jsonl'))},indent=2))
