from pathlib import Path
import numpy as np,json
rows=[]
ids=set()
for j in range(20):
    for i,x,v in json.loads(Path(f'train068-{j}/train068.json').read_text()):
        assert 17000000+j*10000<=i<17000000+(j+1)*10000 and i not in ids
        ids.add(i)
        rows.append((x,.5 if v==0 else float(v>0)))
X,y=map(np.asarray,zip(*rows))
w=np.zeros(X.shape[1])
L=np.eye(len(w))*2
L[0,0]=.01
for _ in range(40):
    p=1/(1+np.exp(-X@w))
    step=np.linalg.solve(X.T@(X*(p*(1-p))[:,None])+L,X.T@(y-p)-L@w)
    w+=step
    if np.linalg.norm(step)<1e-8:break
assert np.isfinite(w).all()
out=dict(weights=w.tolist(),margin=.025,observations=len(rows),deals=200000)
print('FIT068'+json.dumps(out))
Path('policy068.json').write_text(json.dumps(out,indent=2))

