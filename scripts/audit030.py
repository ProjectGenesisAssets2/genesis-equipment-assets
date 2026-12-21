"""Reconstruct both selectors and estimate the separate cost of risk control."""
import json,numpy as np
from pathlib import Path
from selector029 import Selector as Old
from selector030 import Selector,M
from fit030 import fit
assert fit('result029/sessions.json')==M
root=Path('result030')
sessions=json.loads((root/'sessions.json').read_text())
summary=json.loads((root/'summary.json').read_text())
assert len(sessions)==16 and all(len(g)==8000 for g in sessions)
cuts=[317,782,1119,1625]
def ci(z):
    return (z.mean()+np.array([0,-1,1])*2.131449546*z.std(ddof=1)/4).tolist()
report={}
for s in range(4):
    blocks=[];windows=[];all_windows=[]
    for j,session in enumerate(sessions):
        old=Old();new=Selector();plain=Selector()
        group=[]
        for h,row in enumerate(session[s*2000:s*2000+2000]):
            i,scenario,t,k,a,b,x,y,p=row
            assert s==scenario and i==400000+8000*j+2000*s+h
            assert t==[3,4,3+((sum(h>=c for c in cuts)+j)%2),1][s]
            assert old.choose(0)==a and new.choose_key(k)==b
            assert max(abs(x),abs(y))<=200
            c=0
            if k:
                c=int((1-plain.p)*M[0]['values'][k]['diff']+plain.p*M[1]['values'][k]['diff']>0)
                old.update(a,[x,y][a])
            else:assert x==y
            new.observe(k,b,[x,y][b])
            plain.observe(k,c,[x,y][c])
            assert new.p==p
            group.append([x,y,[x,y][a],[x,y][b],[x,y][c]])
            if s==2 and any(cut<=h<cut+100 for cut in cuts):
                all_windows.append(group[-1])
                if k:windows.append([int(a==t-3),int(b==t-3)])
        blocks.append(group)
    v=np.array(blocks)
    d=summary[str(s)]
    assert v[:,:,:4].sum((0,1)).tolist()==d['net_023_026_029_030']
    assert (v[:,:,:4]==-200).sum((0,1)).tolist()==d['busts']
    for field,L in [('delta_ci',2000),('early_ci',400)]:
        assert np.allclose(d[field],ci((v[:,:L,3]-v[:,:L,2]).mean(axis=1)*100))
    report[s]=dict(no_risk_net=float(v[:,:,4].sum()),no_risk_busts=int((v[:,:,4]==-200).sum()),
        risk_delta_ci=ci((v[:,:,3]-v[:,:,4]).mean(1)*100),
        bust_delta_ci=ci(((v[:,:,3]==-200).sum(1)-(v[:,:,2]==-200).sum(1)).astype(float)))
    if s==2:
        report[s].update(first100_eligible=len(windows),fixed_mode_agreement=np.mean(windows,axis=0).tolist(),
            first100_net=np.sum(all_windows,axis=0).tolist())
    print(s,d,report[s])
(root/'audit.json').write_text(json.dumps(report,indent=2))
