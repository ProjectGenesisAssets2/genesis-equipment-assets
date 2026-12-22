"""Read-only reconciliation of disjoint test blocks; no training."""
from pathlib import Path
import numpy as np,json,math
p=Path('result043')
x=np.array(json.loads((p/'all.json').read_text()))
summary=json.loads((p/'summary.json').read_text())
assert x.shape==(16,2500,8) and np.isfinite(x).all()
assert np.array_equal(np.sort(x[:,:,0].ravel()),np.arange(2600000,2640000))
assert np.max(abs(x[:,:,2:6]))<=200 and np.all(x[:,:,6:]>=0)
for j in range(16):
 for tag in range(5):
    sub=x[j,x[j,:,1]==tag]
    assert np.array_equal(sub[:,0],2600000+j*2500+tag*500+np.arange(500))
    for k in range(2):
        prior_changes=np.cumsum(sub[:,6+k])
        assert (sub[prior_changes==0,3+k]==sub[prior_changes==0,2]).all()
for tag in range(6):
 a=x if tag==5 else np.array([b[b[:,1]==tag] for b in x])
 d=summary[str(tag)]
 assert np.allclose(a[:,:,2:6].sum((0,1)),d['net']) and np.allclose(a[:,:,6:].sum((0,1)),d['edits'])
 for k in (1,2):
    for z in (0,3):
        v=(a[:,:,2+k]-a[:,:,2+z]).mean(1)*100
        m=v.mean();half=2.131449546*v.std(ddof=1)/4
        assert np.allclose(d['delta'][f'{k}-{z}'],[m,m-half,m+half])
 print(tag,d['net'],d['edits'],np.round(list(d['delta'].values()),2))
