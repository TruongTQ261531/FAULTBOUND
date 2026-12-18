from pathlib import Path
import gzip,random,json,hashlib,csv,zipfile,io
from decimal import Decimal as D
r=Path("run_PR656")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((r/(n+".json")).read_bytes())
a=r/"artifact"
b=load("manifest_before_ranking")
assert b['reference']==load("frozen")==load("inputs_before_processing")["manifest"]
assert b["source_sha256"]==sha(r/"inputs_before_processing.json")
assert b["inputs"]==load("stage_inputs")
prev={}
for entry in b["inputs"]:
    s="activemq/"+entry["pr"]+"_build1/stage_single"
    p=a/"processed_test_result"/s/"test_class.csv.zip"
    h=a/"evaluation/tcp_features"/s/"historical.csv"
    assert sha(p)==entry["test_class_sha256"] and sha(h)==entry["historical_sha256"]
    z=zipfile.ZipFile(p)
    rows=list(csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())))
    hist=list(csv.DictReader(h.open()))
    data={x["testclass"]:(D(x["duration"]),int(x["outcome"])) for x in rows}
    assert len(data)==len(rows)==len(hist)==len(set(x["testclass"] for x in hist))==entry["classes"]
    assert all(x["testclass"] in data and D(x["last_duration"])==prev.get(x["testclass"],(0,0))[0] for x in hist)
    assert all(int(x["last_outcome"])==prev.get(x["testclass"],(0,0))[1] for x in rows)
    if not prev:
        assert len(data)==411 and not any(v for _,v in data.values())
        prev=data
q=load("QTF")
assert q==load("result")["QTF"] and load("Random")==load("result")["Random"]
p=a/"evaluation/prioritized_tests"/s/"QTF_0.json.gz"
assert sha(p)==q["order_sha256"]
t=json.load(gzip.open(p))
rng=random.Random(10)
keys={n:(float(prev.get(n,(0,0))[0])+1e-6,rng.uniform(0,1)) for n in data}
assert [x["name"] for x in t]==sorted(data,key=keys.get) and len(t)==325
for x in t:
    n=x["name"]
    d,v=data[n]
    assert (x["prio_score"],x["tie_score"])==keys[n]
    assert (x["duration"],x["outcome"],x["last_outcome"])==(float(d)+.001,v,prev.get(n,(0,0))[1])
assert sum(v for d,v in data.values())==1
cost=[x["duration"] for x in t]
i=next(j for j,x in enumerate(t) if x["outcome"])
raw=(sum(cost[i:])-cost[i]/2)/sum(cost)
assert raw==q["raw"] and D(str(round(raw,3)))==D(q["rounded"])
total=sum(d for d,v in data.values())
assert total==D("4561.209") and total+len(t)*D(".001")==D("4561.534")
print(dict(unique=len(data),seen=len(data.keys()&prev.keys()),passes=324,failures=1,fail_rank=i+1,raw=raw,adjusted_seconds=4561.534))
