"""Fit and calibrate call values. No archived matches or test files are read."""
import json
import hashlib
import math
from pathlib import Path
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from ev_fit import export
from dolly_ev import predict

train=[[] for _ in range(3)]
dev=[]
sources={}
for batch in range(20):
    path=Path(f'calls-{batch}.json')
    raw=path.read_bytes()
    sources[path.name]=hashlib.sha256(raw).hexdigest()
    data=json.loads(raw)
    assert len(data)==5000
    for j,(deal,net,xs) in enumerate(data):
        assert deal==1300000000+batch*10000+j and math.isfinite(net)
        assert all(len(x)==38 and x[13]>0 and all(map(math.isfinite,x)) for x in xs)
        if j<3750:
            for x in xs:
                train[(j//250)%3].append((x,(net+x[14])/math.expm1(x[12])))
        else:
            dev.append((batch, j, net, xs))

heads=[]
X_dev=np.array([x for _,_,_,xs in dev for x in xs])
scores=[]
for pairs in train:
    X,y=map(np.asarray,zip(*pairs))
    reg=HistGradientBoostingRegressor(max_iter=75,max_leaf_nodes=12,
        learning_rate=.075,min_samples_leaf=100,l2_regularization=5,
        early_stopping=False,random_state=730)
    reg.fit(X,y)
    out=reg.predict(X_dev)
    head=export(reg)
    assert np.allclose([predict(head,x) for x in X_dev[:500]],out[:500],atol=1e-10,rtol=0)
    heads.append(head)
    scores.append(out)
    print('fit',len(y),flush=True)

mus=np.mean(scores,axis=0)
sds=np.std(scores,axis=0,ddof=1)
grid=[]
for penalty in [0.,.5,1.,1.5,2.,3.,4.]:
    upper=mus+penalty*sds
    k=0
    totals=np.zeros((20,5))
    changes=0
    for batch,j,net,xs in dev:
        for idx,x in enumerate(xs):
            if upper[k+idx]<0:
                totals[batch,(j-3750)//250]+=(-x[14]-net)*.4
                changes+=1
                break
        k+=len(xs)
    assert k==len(upper)
    domains=[]
    for arr in (totals[:8],totals[8:]):
        domains.append([float(arr.mean()),float(arr.std(ddof=1)/np.sqrt(arr.size))])
    grid.append(dict(penalty=penalty,changes=changes,domains=domains,
                     criterion=min(mu-se for mu,se in domains)))
best=max(grid,key=lambda r:r['criterion'])
print('dev',len(dev),len(mus),best)
model=dict(heads=heads,penalty=best['penalty'],train_states=sum(map(len,train)))
raw=json.dumps(model,separators=(',',':'),allow_nan=False).encode()
Path('value-call.json').write_bytes(raw)
Path('sources.json').write_text(json.dumps(sources,indent=2))
Path('call-dev.json').write_text(json.dumps(grid,indent=2))
print('frozen',hashlib.sha256(raw).hexdigest(),len(raw))
