import json,numpy as np
from pathlib import Path
root=Path('result032-diagnose')
a=np.array(json.loads((root/'variants.json').read_text()))
v=np.array(json.loads(Path('result032/all.json').read_text()))
b=np.array([r[r[:,1]==1] for r in v])
assert a.shape==(16,1000,4) and (a[:,:,0]==b[:,:,0]).all()
assert np.max(abs(a[:,:,1:]))<=200
out={}
for i,key in enumerate(('omit_turn','omit_river_bet','omit_river_call'),1):
    x=a[:,:,i]
    diff=(x-b[:,:,3]).sum(1)/10
    out[key]=dict(net=x.sum(),busts=int((x==-200).sum()),delta_vs_032=(diff.mean()+np.array([0,-1,1])*2.131449546*diff.std(ddof=1)/4).tolist())
print(out)
(root/'summary.json').write_text(json.dumps(out,indent=2))
