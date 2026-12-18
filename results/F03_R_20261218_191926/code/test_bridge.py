import argparse,sys,json,gzip,tempfile,itertools,unittest,random
from pathlib import Path
from fractions import Fraction as Q
import lrts_pair as lp
def make(order):
    return [dict(name=c,duration=(ord(c)%7+1),outcome=int(c in 'ABCD'),prio_score=1) for c in order]
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    with gzip.open(path,'wt') as f:json.dump(obj,f)

class Test(unittest.TestCase):
    def test_inputs(self):
        a=make('ABCDXYZ')
        for k,v in [('name','C'),('outcome',0),('duration',1),('duration',-1),('prio_score',2)]:
            b=make('ABCDXYZ')
            b[0][k]=v
            with self.assertRaises(ValueError):lp.pair(a,b)
        with self.assertRaises(ValueError):lp.pair(a,a[:-1])
        with self.assertRaises(ValueError):lp.pair([],[])
        with self.assertRaises(ValueError):lp.pair(make('XYZ'),make('YXZ'))
    def test_ties(self):
        a=make('AZBCXDY')
        for k in range(1,8):
            for i,row in enumerate(a):row['prio_score']=int(i>=k)
            vals=[lp.unique(left+right) for left in itertools.permutations(a[:k]) for right in itertools.permutations(a[k:])]
            self.assertEqual((min(vals),max(vals)),lp.tie_range(a))
    def test_fixture(self):
        a,b=make('ABCDXYZ'),make('XZBYCDA')
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            z=root/'activemq/PR-1010_build1/stage_single'
            dump(z/'QTF_0.json.gz',a)
            dump(z/'ML_fall_0.json.gz',b)
            self.assertEqual(lp.run(root)['coverage'],'0/3')
            # A temporary miniature contract isolated from the real pilot.
            from unittest.mock import patch
            with patch.object(lp,'PILOT',{'1010':(7,4,str(lp.unique(a)),'0.999',str(lp.unique(b))),
                                           '1012':lp.PILOT['1012'],'1013':lp.PILOT['1013']}):
                result=lp.run(root)
                self.assertEqual(result['coverage'],'1/3')
                self.assertFalse(result['matched']['1010']['refit_matches_published_at_3dp'])
    def test_upstream(self):
        if 'eval_tcp' not in sys.modules: self.skipTest('Use --evaluation for upstream integration')
        # Upstream QTF, ML_fall and export, synthetic inputs only.
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            eval_const.feadir=str(root/'features')
            eval_const.mldir=str(root/'ml')
            eval_const.orderedtestdir=str(root/'orders')
            tail=Path('demo/PR-1_build1/stage_single')
            hist=root/'features'/tail/'historical.csv'
            hist.parent.mkdir(parents=True)
            rows=make('ABCXYZD')
            hist.write_text('testclass,last_duration\n'+''.join(f"{r['name']},{i+1}\n" for i,r in enumerate(rows)))
            dump(root/'ml/demo/prediction/PR-1_build1/stage_single'/'ml_fall_0.json.gz',dict(zip('ABCXYZD',[.3,.6,.2,-.2,.9,-.1,.6])))
            tests=[eval_utils.Test(r['name'],r['duration']+.001,r['outcome'],0) for r in rows]
            got=[]
            for method in ['QTF','ML_fall']:
                runner=eval_tcp.TestPrioritization(tests,'demo',method,'PR-1',1,'single')
                order=runner.run_tcp(0)
                eval_utils.save_ordered_tests(order,'demo','PR-1',1,'single',method,0)
                loaded,_=lp.load(root/'orders'/tail/(method+'_0.json.gz'))
                self.assertAlmostEqual(float(lp.unique(loaded)),float(eval_metric.compute_metrics(order)['APFDc_uniqueBug']),places=12)
                got.append(loaded)
            self.assertEqual(lp.pair(*got)['failed'],4)
if __name__=='__main__':
    if '--evaluation' in sys.argv:
        sys.path.insert(0,sys.argv.pop(sys.argv.index('--evaluation')+1))
        sys.argv.remove('--evaluation')
        import eval_tcp,eval_utils,eval_metric,eval_const
    unittest.main(verbosity=2)
