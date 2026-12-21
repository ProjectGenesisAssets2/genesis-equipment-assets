"""Estimate profiles from archived fixed-opponent sessions only."""
import bisect,json,hashlib,sys,math,statistics
from pathlib import Path
def fit(file):
    data=Path(file).read_bytes()
    assert hashlib.sha256(data).hexdigest()=='bc348f54e913f5ed9831fd6d650bf1d2d61aaab0315ec608ef3c1e9565deda44'
    rows=[r for g in json.loads(data) for r in g if r[1] in (0,1)]
    model=[]
    for s in (0,1):
        quiet=[r[6] for r in rows if r[1]==s and not r[3]]
        hist=[quiet.count(x) for x in [-4,-3,-2,-1,.5,1,2,3,4]]
        hist.append(len(quiet)-sum(hist))
        values={}
        for k in ('pre0','pre1','post0','post1','post2'):
            pairs=[r[6:8] for r in rows if r[1]==s and r[3]==k]
            delta=[y-x for x,y in pairs]
            histories=[[0]*7 for _ in range(2)]
            for pair in pairs:
                for arm,v in enumerate(pair):histories[arm][bisect.bisect_right([-199,-20,0,5,20,199],v)]+=1
            values[k]=dict(payout=histories,diff=statistics.mean(delta),se=statistics.stdev(delta)/math.sqrt(len(delta)),
                risk=sum((y==-200)-(x==-200) for x,y in pairs)/len(delta))
        model.append(dict(hist=hist,values=values))
    return model
if __name__=='__main__':print(json.dumps(fit(sys.argv[1]),indent=2))
