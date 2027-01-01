"""Regression on independent seeds. No benchmark selection."""
import json
from pathlib import Path
from ev_host import run,fullgame,layout,shard,n
from dolly21 import Robust21
from dolly_acpc import Academic,distribution,visible_history
from acpc_features import features
from copy import deepcopy

assert visible_history(100,[(1,0,1,50,150,0),(0,0,2,200,200,200)],[300,100])==[(1,0,1,0.),(0,0,2,1.)]
assert distribution([1]*8,{1:None},None,[100,100])=={(1,None):1.}
assert set(distribution([1]*8,{0:None,1:None},None,[20000,100]))=={(0,None),(1,None)}
assert distribution([1]*8,{0:None,1:None,3:400},400,[345,205])[(3,400)]==6
assert features((0,51),(1,2,4),1,[1,1],[])==features((51,0),(4,2,1),1,[1,1],[])
stats=dict(seats=n,active=0,equivalent=0,stable=0,changing=0)
for kind in ['stable','changing']:
    for j in range(64):
        stacks,ids,_=layout(25*j,880000+shard)
        if n==2 and j%2==0:stacks=[400,400]
        g=fullgame(stacks)
        key=6500000000+1000*shard+int(kind=='changing')*100+j
        a=Academic(n,'audit')
        cp=deepcopy(a.snapshot())
        r=run(key,a,stacks,g,ids,kind)
        other=Academic(n,'audit',snapshot=cp)
        assert r==run(key,other,stacks,g,ids,kind)
        assert a.risk==other.risk and a.snapshot()==other.snapshot()
        assert a.seat is None and a.observed
        if n==2 and stacks==[400,400]:
            assert a.supervised and len(a.elicited)==r['decisions']
            stats['active']+=1
        else:
            assert not a.supervised
            control=Robust21(n,'audit')
            assert r==run(key,control,stacks,g,ids,kind)
            assert control.risk==a.risk
            stats['equivalent']+=1
        stats[kind]+=1
print(stats)
Path(f'check-{n}.json').write_text(json.dumps(stats))
