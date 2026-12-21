import json,numpy as np
from pathlib import Path
read=lambda f:json.loads(Path(f).read_text())
policy=read('model032/policy.json')
report=read('model032/training.json')
eligible={}
for k,(n,m,se) in report.items():
    context,a=k.split('_')
    if n>=120 and m-2*se>0:
        eligible[context]=max((m-2*se,a),eligible.get(context,(0,'')))
assert {k:a for k,(_,a) in eligible.items()}==policy
blocks=read('result032/all.json')
summary=read('result032/summary.json')
assert len(blocks)==16 and all(len(b)==4000 for b in blocks)
assert sorted(r[0] for b in blocks for r in b)==list(range(700000,764000))
total=np.zeros((16,2))
for t in range(1,5):
    a=np.array([[r for r in block if r[1]==t] for block in blocks])
    assert a.shape==(16,1000,5)
    assert (a[:,:,0]==700000+4000*np.arange(16)[:,None]+1000*(t-1)+np.arange(1000)).all()
    v=a[:,:,2:4];total+=v.sum(1)
    assert np.max(abs(v))<=200
    d=summary[str(t)]
    assert d['net']==v.sum((0,1)).tolist() and d['busts']==(v==-200).sum((0,1)).tolist()
    z=np.diff(v.sum(1),axis=1).ravel()/10
    assert np.allclose(d['delta_ci'],z.mean()+np.array([0,-1,1])*2.131449546*z.std(ddof=1)/4)
    assert d['edits']==a[:,:,4].sum()
    print(t,d)
print('total',total.sum(0))
