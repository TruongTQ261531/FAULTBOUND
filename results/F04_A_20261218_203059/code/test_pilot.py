"""Bridge regression with surrogate IDs on stored ABB coordinates, no ActiveMQ claims."""
import json,tempfile
from pathlib import Path
from pilot import main
def run():
    got=0
    index={(r['source'],r['cycle']):r for r in map(json.loads,Path('results/certificates.jsonl').read_text().splitlines())
           if r['pair']=='duration-ml-APFDc'}
    with tempfile.TemporaryDirectory() as td:
        file=Path(td)/'pilot.json'
        for f in sorted(Path('inputs').glob('*.jsonl')):
            for line in f.read_text().splitlines():
                c,label,m,D,a,b,z=json.loads(line)
                if label!='duration-ml-APFDc' or not z['material_possible']:continue
                data={'comparison':'QTF minus ML_fall refit','variant':'LRTS-All','seed':0,'stage':'single',
                      'matched':{'schema_test':{'failure_index':list(range(m)),'APFDc':{'left':a,'right':b,'denominator':D}}}}
                file.write_text(json.dumps(data))
                r=main(file)['schema_test']
                ref=index[f.stem,c]
                if r['strict_winner']['minimum_equalities']!=ref['r'] or r['strict_winner']['degrees']!=ref['degrees'] or r['exclude_002_reversal']['minimum_equalities']!=ref['r_002']: raise AssertionError
                got+=1
    print(got,'bridge checks, ABB coordinates only')
if __name__=='__main__':run()
