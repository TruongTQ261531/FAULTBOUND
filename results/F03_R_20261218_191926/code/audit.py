"""Verify derived ABB certificates without access to raw data or ML libraries."""
import json,sys,hashlib
from pathlib import Path
from linear import certificate
from fractions import Fraction as Q
from collections import defaultdict
def check(x):
    if not x:raise ValueError('audit mismatch')
def run(root):
    source=json.loads((root/'abb.json').read_text())
    obj={}
    for path in sorted(root.glob('*.jsonl')):
        groups=defaultdict(dict)
        for line in path.read_text().splitlines():
            c,name,m,den,x,y,expected=json.loads(line)
            check(len(x)==len(y)==m and c not in groups[name])
            point=json.loads(json.dumps(certificate(x,y,den)))
            check(point==expected)
            groups[name][c]=(m,point)
        ref=source[path.stem]['pairs']
        check(set(ref)==set(groups))
        for name,rows in groups.items():
            s=ref[name]
            check(s['n']==len(rows) and s['agree']==sum(p['agree'] for m,p in rows.values()))
            check(s['possible_002']==sum(p['material_possible'] for m,p in rows.values()))
            check(s['identified']==sum(p['sign_identified'] for m,p in rows.values()))
            for k,v in s['mean'].items():
                check(v==round(sum(float(Q(p[k])) for m,p in rows.values())/len(rows),6))
        primary=groups['duration-ml-APFDc']
        obj[path.stem]={'checked':sum(map(len,groups.values()))}
        for k in (2,3):
            eligible=[p for m,p in primary.values() if m>=k and p['agree']]
            obj[path.stem]['k'+str(k)]={'eligible_agree':len(eligible),'possible_002':sum(k in p['material_k'] for p in eligible)}
        obj[path.stem]['agree_m_at_least_3']=sum(p['agree'] for m,p in primary.values() if m>=3)
    check(set(obj)=={'paintcontrol_all','paintcontrol_first','iofrol_all','iofrol_first'})
    print(json.dumps(obj,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
