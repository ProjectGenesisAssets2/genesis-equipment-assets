"""Additional matched estimates, clustered by deal (both seat rotations)."""
import numpy as np
import json,pathlib
root=pathlib.Path('result024')
x=np.loadtxt(root/'all.csv',delimiter=',').reshape(10000,2,2,8)
v=x[:,:,:,4]
s=json.loads((root/'summary.json').read_text())
for i,k in enumerate(['19','23']):
    assert s[k]['busts']==int((v[:,:,i]==-200).sum())
    assert s[k]['shoves']==x[:,:,i,5].sum()
    assert s[k]['seats']==v[:,:,i].sum(0).tolist()
# Delta method using one paired influence value per independent deal.
def ratio(a,b):
    r=a.mean(0)/b.mean(0)
    return r,(a-b*r)/b.mean(0)
def bounds(m,z):
    return (m+np.array([0,-1,1])*1.96*z.std(ddof=1)/np.sqrt(len(z))).tolist()
net=v.sum(1)
r,z=ratio(np.maximum(v,0).sum(1),-np.minimum(v,0).sum(1))
m,u=ratio(net[:,1],net[:,0])
d=v[:,:,1]-v[:,:,0]
out=dict(relative_net_pct_ci=bounds(100*(m-1),100*u),
         ratio_difference_ci=bounds(r[1]-r[0],z[:,1]-z[:,0]),
         better_equal_worse=[int(a.sum()) for a in (d>0,d==0,d<0)],
         delta_by_block=d.reshape(10,-1).sum(axis=1).tolist(),
         delta_by_seat=d.sum(0).tolist())
print(out)
(root/'comparison.json').write_text(json.dumps(out,indent=2))
