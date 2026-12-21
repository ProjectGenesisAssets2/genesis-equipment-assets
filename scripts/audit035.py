import json,numpy as np,hashlib
from pathlib import Path
def ci(x):
    return np.round(x.mean()+np.array([0,-1,1])*1.96*x.std(ddof=1)/len(x)**.5,4).tolist()
summary={}
for n in range(3,11):
    folder=Path(f'table035-{n}')
    blob=(folder/'table.json').read_bytes()
    table=json.loads(blob)
    assert table['players']==n and table['rows']
    for order in table['rows'].values():
        assert len(set(order))==len(order) and set(order)<=set(range(4)) and order[-1]==1
    r=np.array(json.loads((folder/'pairs.json').read_text()))
    assert r.shape==(6000,6) and (r[:,0]==np.arange(10000,16000)).all()
    assert (r[:,1]==np.arange(6000)//2000).all()
    assert r[:,2:5].min()>=-200 and r[:,2:5].max()<=(n-1)*200 and np.isfinite(r).all()
    assert (r[:,5]>=0).all() and (r[r[:,5]==0,2:5]==.5).all() and (r[r[:,5]==0,0]%n==1).all()
    groups={}
    for label,v in [('all',r)]+[(str(i),r[r[:,1]==i]) for i in range(3)]:
        old,x,call=v[:,2:5].T
        groups[label]=dict(net=[old.sum(),x.sum(),call.sum()],bb=ci(x),delta021=ci(x-old),delta_call=ci(x-call),
            busts=[int((p==-200).sum()) for p in (old,x,call)])
    summary[n]=dict(groups=groups,decisions=int(r[:,5].sum()),rules=len(table['rows']),sha256=hashlib.sha256(blob).hexdigest())
    print(n,groups['all'],[groups[str(i)]['bb'][0] for i in range(3)])
Path('tables035.json').write_text(json.dumps(summary,indent=2))
