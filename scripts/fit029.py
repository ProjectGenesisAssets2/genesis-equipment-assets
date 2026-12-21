"""Fit two historical return profiles using chosen payouts only."""
import json,hashlib,bisect
from pathlib import Path
def fit(path):
    data=Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest()=='79733a71041fd1fc2d47d34e0393ca92d1f8cb100221e103bb08352e31e802fe'
    cuts=[-199,-20,0,5,20,199]
    hist=[[[0]*7 for a in range(2)] for s in range(2)]
    total=[[0.,0.],[0.,0.]]
    for session in json.loads(data):
        for _,s,k,a,v,*_ in session:
            if k:
                hist[s-3][a][bisect.bisect_right(cuts,v)]+=1
                total[s-3][a]+=v
    means=[[total[s][a]/sum(hist[s][a]) for a in range(2)] for s in range(2)]
    return dict(cuts=cuts,hist=hist,means=means)
if __name__=='__main__':
    import sys
    print(json.dumps(fit(sys.argv[1]),indent=2))
