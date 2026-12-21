import json,hashlib,numpy as np
from pathlib import Path
out={}
for n in range(3,11):
    p=Path(f'switch041-{n}/test.json')
    d=json.loads(p.read_bytes());a=np.array(d['rows'])
    assert d['n']==n and a.shape==(4000,7) and np.isfinite(a).all()
    t=0
    for i,(j,u,b,v,active,signal,edit) in enumerate(a):
        assert j==i and active==int(t>0) and signal in [0,1] and u==(v if active else b)
        assert edit in (0,1) and (edit or u==b)
        t=100 if signal else max(0,t-1)
        stacks=[(86,144,222,390,702)[(p+i//50)%5] for p in range(n)]
        assert all(-stacks[i%n]<=2*x<=sum(stacks)-stacks[i%n]+1e-6 for x in (u,b,v))
    blocks=a[:,1:].reshape(4,1000,6).sum(axis=1)
    out[n]=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),blocks=blocks.tolist())
    print(n,blocks[:,3],np.round(blocks[:,0]-blocks[:,1]))
s=np.sum([d['blocks'] for d in out.values()],axis=0)
print(s,s.sum(axis=0))
Path('switch041.json').write_text(json.dumps(out,indent=2))
