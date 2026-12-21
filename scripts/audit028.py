import json,numpy as np,hashlib
from pathlib import Path
rows=json.loads(Path('result028/sessions.json').read_text())
out=json.loads(Path('result028/summary.json').read_text())
for style in (3,4):
    sums=[];late=[];mem=[]
    for j,block in enumerate(rows):
        n=[0,0];net=[0,0]
        sub=[r for r in block if r[1]==style]
        assert len(sub)==3000
        for h,(i,t,k,a,v,b,c) in enumerate(sub):
            assert i==100000+3000*j+h and v==[b,c][a] and max(abs(b),abs(c))<=200
            u=int.from_bytes(hashlib.sha256(repr(('Dolly026','explore',i)).encode()).digest()[4:8],'big')
            if min(n)<40: expected=int(n[0]>n[1])
            elif u%10==0:expected=u//10%2
            else:expected=int(net[1]/n[1]>net[0]/n[0])
            assert expected==a
            if k:
                n[a]+=1;net[a]+=v
                if h>=2000:late.append(a)
            else:assert b==c
        mem.append(dict(n=n,net=net))
        sums.append(np.sum([r[4:] for r in sub],axis=0))
    z=np.array(sums)
    assert z.sum(0).tolist()==out[str(style)]['net_online_023_026']
    assert np.isclose(np.mean(late),out[str(style)]['late_fraction_026'])
    print(style,out[str(style)],'sessions beating 023',sum(z[:,0]>z[:,1]))
    Path(f'result028/memory{style}.json').write_text(json.dumps(mem))
