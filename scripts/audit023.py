"""Recompute the paired comparison from archived GitHub CSV only."""
import pathlib,hashlib,json,csv,numpy as np
root=pathlib.Path('result023')
d=json.loads((root/'summary.json').read_text())
rows=np.loadtxt(root/'all.csv',delimiter=',').reshape(10000,2,2,8)
decks=np.array([int.from_bytes(hashlib.sha256(repr(('Dolly023','deck',i)).encode()).digest()[:8],'big')%2**32 for i in range(10000)])
assert len(set(decks))==10000
assert (rows[:,:,:,2]==decks[:,None,None]).all()
assert (rows[:,:,:,0]==np.arange(10000)[:,None,None]).all()
assert (rows[:,:,:,1]==np.arange(2)[None,:,None]).all()
assert (rows[:,:,:,3]==np.array([19,23])).all()
def ci(x):
    v=x.mean(axis=1)*100
    return v.mean()+np.array([0,-1,1])*1.96*v.std(ddof=1)/100
result={}
for idx,k in enumerate(['19','23']):
    v=rows[:,:,idx,4]
    assert np.isfinite(v).all() and np.max(abs(v))<=200
    assert d[k]['net']==v.sum() and np.allclose(d[k]['bb100_ci'],ci(v))
    assert np.isclose(d[k]['ratio'],np.maximum(v,0).sum()/-np.minimum(v,0).sum())
    assert np.allclose(d[k]['margin_ci'],ci(v+.3*np.minimum(v,0)))
    result[k]=dict(blocks=v.reshape(10,-1).sum(1).tolist(),hands_won=int((v>0).sum()),hands_tied=int((v==0).sum()))
delta=rows[:,:,1,4]-rows[:,:,0,4]
assert np.allclose(ci(delta),d['delta'])
result['changed_outcomes']=int((delta!=0).sum())
result['paired_seeds_and_metrics_verified']=True
(root/'audit.json').write_text(json.dumps(result,indent=2))
print(d,result)
