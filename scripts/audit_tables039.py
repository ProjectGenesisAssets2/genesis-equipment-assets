import numpy as np,json,hashlib
from pathlib import Path
for ver,length in [(38,2000),(39,4000)]:
    out={}
    for n in range(2,11):
        path=Path(f'table0{ver}-{n}/test.json')
        data=json.loads(path.read_bytes())
        x=np.array(data['rows'])
        assert data['n']==n and data['memory']['count']==length and data['memory']['n']==n
        assert x.shape==(length,7) and np.array_equal(x[:,0],np.arange(length))
        assert np.isfinite(x).all() and (x[:,3]<=x[:,2]).all()
        assert (x[x[:,3]==0,1]==x[x[:,3]==0,6]).all()
        delta=x[:,1]-x[:,6]
        out[n]=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),net=x[:,1].sum(),control=x[:,6].sum(),
            decisions=int(x[:,2].sum()),edits=int(x[:,3].sum()),layers=int(x[:,4].sum()),splits=int(x[:,5].sum()),
            observations=sum(v[0] for v in data['memory']['data'].values()),blocks=delta.reshape(-1,1000).sum(1).tolist())
        print(ver,n,round(out[n]['net'],2),round(delta.sum(),2),out[n]['edits'],out[n]['blocks'])
    print({k:sum(d[k] for d in out.values()) for k in ('net','control','decisions','edits','layers','splits','observations')})
    Path(f'tables0{ver}.json').write_text(json.dumps(out,indent=2))
