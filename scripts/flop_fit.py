"""Estimate values above folding, in BB, under three range assumptions."""
import csv, json, hashlib
from pathlib import Path
import numpy as np

X=[]; Y=[]; P=[]; A=[]; decks=set()
for part in range(16):
    with open(f'raw/roll-{part}.csv') as fp:
        rows=list(csv.DictReader(fp))
    assert len(rows)==4000
    for i,r in enumerate(rows):
        seed=14100000000+10000*part+i
        assert int(r['seed'])==seed
        d=hashlib.sha256(bytes(np.random.default_rng(seed).permutation(52).astype(np.uint8))).hexdigest()
        assert r['deck']==d and d not in decks
        decks.add(d)
        X.append([1.]+[float(r['x'+str(j)]) for j in range(45)])
        Y.append([0.,float(r['call'])/100,float(r['raise'])/100])
        P.append([float(r[k]) for k in ['reach','three','bet']])
        A.append(['fold','call','raise_to'].index(r['base']))
X,Y,P,A=map(np.asarray,(X,Y,P,A))
assert all(np.isfinite(v).all() for v in [X,Y,P]) and P.min()>=0 and P.max()<=1.00001
assert Y.min()>=-194 and Y.max()<=206
tr,dev,test=slice(0,48000),slice(48000,56000),slice(56000,None)
reach,three,bet=P.T
# Relax opponent selection towards a flat range, retaining own reach.
W=np.array([reach*(three+s)*(bet+s) for s in (.0,.2,.6)])
W/=W[:,tr].mean(axis=1,keepdims=True)
ridge=20*np.eye(X.shape[1]);ridge[0,0]=0
heads=[]
for w in W[:,tr]:
    xtw=X[tr].T*w
    heads.append(np.linalg.solve(xtw@X[tr]+ridge,xtw@Y[tr,1:]).T)
heads=np.round(heads,10)
assert np.isfinite(heads).all()
V=np.zeros((3,len(A),3))
V[:,:,1:]=np.einsum('dkf,nf->dnk',heads,X)
idx=np.arange(len(A))
best=V.mean(axis=0).argmax(axis=1)
adv=(V[:,idx,best]-V[:,idx,A]).min(axis=0)
def assess(split,margin):
    take=(A<2)&(adv>margin)
    chosen=np.where(take,best,A)
    delta=(Y[idx,chosen]-Y[idx,A])[split]
    w=W[:,split];w=w/w.sum(axis=1,keepdims=True)
    gain=w@delta
    se=np.sqrt((w*w*(delta-gain[:,None])**2).sum(axis=1))
    return dict(changes=int(take[split].sum()),gainBB=gain.tolist(),se=se.tolist(),
                effective_n=(1/(w*w).sum(axis=1)).tolist(),
                transitions=np.bincount((A*3+chosen)[split],minlength=9).reshape(3,3).tolist())
grid=[0.,.5,1.,2.]
tuning=[assess(dev,m) for m in grid]
k=max(range(len(grid)),key=lambda j:(min(tuning[j]['gainBB']),grid[j]))
fit=dict(margin=grid[k],heads=heads.tolist())
metrics=dict(n=[48000,8000,8000],grid=grid,dev=tuning,margin=grid[k],test=assess(test,grid[k]))
for file,data,tag in [('model.json',fit,'FITJSON'),('fit.json',metrics,'METRICS')]:
    txt=json.dumps(data,separators=(',',':'),allow_nan=False)
    Path(file).write_text(txt+'\n')
    print(tag+'='+txt)
