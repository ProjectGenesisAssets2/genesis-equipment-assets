import numpy as np,json
from pathlib import Path
x=np.array([json.loads(Path(f'duel044-{j}/duel.json').read_text()) for j in range(16)])
assert x.shape==(16,2000,5) and np.isfinite(x).all() and abs(x[:,:,3]).max()<=200
d={}
for tag in (40,34):
    per_seat=[]
    for seat in [0,1]:
        a=np.array([b[(b[:,1]==tag)&(b[:,2]==seat)] for b in x])
        assert a.shape==(16,500,5) and np.array_equal(a[:,:,0].ravel(),np.arange(2800000,2808000))
        per_seat.append(a[:,:,3])
    net=np.array(per_seat)
    z=net.mean((0,2))*100
    e=2.131449546*z.std(ddof=1)/4
    d[tag]=dict(hands=net.size,netBB=net.sum(),perSeat=net.sum((1,2)).tolist(),
        bb100=[z.mean(),z.mean()-e,z.mean()+e],blocks=z.tolist(),positive=int(sum(z>0)),
        wins=int((net>0).sum()),losses=int((net<0).sum()),ties=int((net==0).sum()),busts=int((net==-200).sum()),fullwins=int((net==200).sum()),rest=net[abs(net)<200].sum())
print(d)
Path('duel044.json').write_text(json.dumps(d,indent=2))
