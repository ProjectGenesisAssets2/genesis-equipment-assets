from pathlib import Path
import numpy as np,json
v=np.array(json.loads(Path('result037/all.json').read_text()))
d=json.loads(Path('result037/summary.json').read_text())
assert v.shape==(16,5000,6)
assert (np.sort(v[:,:,0].ravel())==np.arange(1100000,1180000)).all()
assert abs(v[:,:,2:4]).max()<=200
assert (v[:,:,4]<=v[:,:,5]).all()
for k in range(5):
    a=np.array([x[x[:,1]==k] for x in v])
    assert (a[:,:,0]==1100000+np.arange(16)[:,None]*5000+k*1000+np.arange(1000)).all()
    y=a[:,:,2:4];z=(y[:,:,1]-y[:,:,0]).sum(1)/10
    r=d[str(k)]
    assert np.allclose(r['delta_ci'],z.mean()+np.array([0,-1,1])*2.131449546*z.std(ddof=1)/4)
    assert r['net']==y.sum((0,1)).tolist() and r['busts']==(y==-200).sum((0,1)).tolist()
    assert r['choices']==a[:,:,4:].sum((0,1)).tolist()
    print(k,r)
print(v[:,:,2:].sum((0,1)),(v[:,:,2:4]==-200).sum((0,1)))
