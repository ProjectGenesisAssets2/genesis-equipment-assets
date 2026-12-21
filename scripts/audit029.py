"""Audit only recorded hands. Never feed counterfactual rewards to the selector."""
import hashlib,json,numpy as np
from pathlib import Path
from selector029 import Selector,profiles
from fit029 import fit
assert fit('result028/sessions.json')==profiles
root=Path('result029')
sessions=json.loads((root/'sessions.json').read_text())
summary=json.loads((root/'summary.json').read_text())
assert len(sessions)==16 and all(len(s)==8000 for s in sessions)
report={}
for s in range(4):
    vals=[];rates=[];after=[]
    for j,block in enumerate(sessions):
        agent=Selector()
        n=[0,0];sums=[0.,0.]
        gains=[]
        for h,row in enumerate(block[2000*s:2000*(s+1)]):
            i,scenario,t,k,a,b,x,y,p=row
            assert i==200000+8000*j+2000*s+h and s==scenario and t==[3,4,3+((h//500+j)%2),2][s]
            u=int.from_bytes(hashlib.sha256(repr(('Dolly026','explore',i)).encode()).digest()[4:8],'big')
            old=int(n[0]>n[1]) if min(n)<40 else ((u//10)%2 if u%10==0 else int(sums[1]/n[1]>sums[0]/n[0]))
            assert old==a and agent.choose(u)==b and max(abs(x),abs(y))<=200
            gains.append([x,y,[x,y][a],[x,y][b]])
            if k:
                agent.update(b,gains[-1][3])
                n[a]+=1;sums[a]+=gains[-1][2]
                rates.append([a,b])
                if s==2 and h>=500 and h%500<100:after.append([a==t-3,b==t-3])
            else:assert x==y
            assert p==agent.p
        vals.append(gains)
    v=np.array(vals)
    d=summary[str(s)]
    assert v.sum((0,1)).tolist()==d['net_023_026_028_029'] and (v==-200).sum((0,1)).tolist()==d['busts']
    for field,L in [('delta_ci',2000),('early_ci',400)]:
        z=(v[:,:L,3]-v[:,:L,2]).mean(axis=1)*100
        assert np.allclose(d[field],z.mean()+np.array([0,-1,1])*2.131449546*z.std(ddof=1)/4)
    report[s]=dict(eligible=len(rates),fraction026=np.mean(rates,0).tolist(),first100_after_switch=np.mean(after,0).tolist() if after else None)
    print(s,d,report[s])
(root/'audit.json').write_text(json.dumps(report,indent=2))
