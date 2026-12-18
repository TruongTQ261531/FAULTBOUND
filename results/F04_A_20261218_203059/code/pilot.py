"""Read a cloud lrts_pair.py report or an explicit normalized row; never infer ranks from summary metrics."""
import json,sys
from pathlib import Path
from minimum import *
def analyse(a,b,d,ids):
    if len(ids)!=len(set(ids)) or len(a)!=len(ids) or len(a)!=len(b) or d<=0:
        raise ValueError('aligned failure IDs, vectors and positive denominator required')
    s=min(b)-min(a)
    u=sum(b)-sum(a)
    if s*u<=0: return {'status':'no_strict_endpoint_agreement'}
    A,B=(b,a) if s>0 else (a,b)
    data={'status':'conditional_on_input_order','endpoint_winner':'QTF' if s>0 else 'ML_refit'}
    for level in (0,1):
        aa=[50*x for x in A]
        bb=[50*x for x in B]
        t=d*level
        cert=linear_minimum(aa,bb,t)
        if cost(cert)!=cost(minimum(aa,bb,t)) or cert is None or residual(*contract(aa,bb,cert),t)>=0:
            raise ArithmeticError('certificate verification failed')
        deg=all_pairs(aa,bb,t)
        if len(ids)<=30:
            direct=[0]*len(ids)
            for i in range(len(ids)):
                for j in range(i):
                    if residual(*contract(aa,bb,(i,j)),t)<0:
                        direct[i]+=1
                        direct[j]+=1
            if direct!=deg:raise ArithmeticError('pair cross-check failed')
        data['strict_winner' if not level else 'exclude_002_reversal']=dict(
            minimum_equalities=cost(cert),candidate_component=[ids[i] for i in cert],
            sufficient_pairs=sum(deg)//2,all_pairs=len(ids)*(len(ids)-1)//2,
            any_partner=[x for x,v in zip(ids,deg) if v==len(ids)-1 and len(ids)>1 and cert],
            degrees=deg)
    return data
def main(path):
    r=json.loads(path.read_text(encoding='utf-8-sig'))
    if r.get('comparison')!='QTF minus ML_fall refit' or r.get('variant')!='LRTS-All' or r.get('seed')!=0 or r.get('stage')!='single':
        raise ValueError('verify scope, normalize a copy using the README')
    if not r.get('matched'):raise ValueError('No pairs. Do not reconstruct from metrics.')
    out={}
    for key,entry in r['matched'].items():
        values=entry['APFDc']
        out[key]=analyse(values['left'],values['right'],values['denominator'],entry['failure_index'])
    return out
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),ensure_ascii=False,indent=2))
