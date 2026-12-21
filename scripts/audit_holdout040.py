import hashlib,json,numpy as np
from pathlib import Path
out={}
for n in range(3,11):
    path=Path('holdout040-%d/test.json'%n)
    data=json.loads(path.read_text())
    x=np.array(data['rows'])
    assert data['n']==n and x.shape==(2000,7) and np.isfinite(x).all()
    assert np.array_equal(x[:,0],np.arange(2000))
    assert (x[x[:,3]==0,1]==x[x[:,3]==0,6]).all()
    for i,r in enumerate(x):
        s=[(74,150,262,352,672)[(p+i//50)%5] for p in range(n)]
        assert all(-s[i%n]<=2*r[k]<=sum(s)-s[i%n]+1e-7 for k in (1,6))
    out[n]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),net=x[:,1].sum(),control=x[:,6].sum(),edits=int(x[:,3].sum()),delta=(x[:,1]-x[:,6]).reshape(2,-1).sum(axis=1).tolist())
    print(n,out[n]['edits'],np.round(out[n]['delta'],1))
print(sum(d['net'] for d in out.values()),sum(d['control'] for d in out.values()),np.sum([d['delta'] for d in out.values()],0))
Path('holdout040.json').write_text(json.dumps(out,indent=2))
