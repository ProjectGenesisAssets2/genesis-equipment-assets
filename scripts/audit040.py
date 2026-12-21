import numpy as np,json,hashlib
from pathlib import Path
out={}
for n in range(2,11):
    path=Path(f'table040-{n}/test.json')
    data=json.loads(path.read_bytes())
    rules=json.loads((path.parent/'rules.json').read_text())
    x=np.array(data['rows'])
    assert data['n']==n and data['memory']['count']==4000 and data['memory']['n']==n
    assert x.shape==(4000,8) and np.array_equal(x[:,0],np.arange(10000,14000))
    assert np.isfinite(x).all() and (x[:,3]<=x[:,2]).all()
    assert (x[x[:,3]==0,1]==x[x[:,3]==0,6]).all()
    for i,r in enumerate(x):
        s=[(40,120,240,400,800)[(p+int(r[0])//50)%5] for p in range(n)]
        seat=int(r[0])%n
        assert all(-s[seat]<=2*r[k]<=sum(s)-s[seat]+1e-7 for k in (1,6,7))
    out[n]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),net=x[:,1].sum(),control=x[:,6].sum(),static=x[:,7].sum(),
        decisions=int(x[:,2].sum()),edits=int(x[:,3].sum()),layers=int(x[:,4].sum()),splits=int(x[:,5].sum()),
        rules=len(rules),blocks=(x[:,1]-x[:,6]).reshape(-1,500).sum(1).tolist())
    print(n,len(rules),out[n]['edits'],x[:,[1,6,7]].sum(0).round(1))
print({k:sum(d[k] for d in out.values()) for k in ('net','control','static','decisions','edits','layers','splits')})
Path('tables040.json').write_text(json.dumps(out,indent=2))
