"""Regression on independent seeds. No benchmark selection."""
from policy_trial import MAIN,CONTROL,OFFSET,CONFIRM
import json
from pathlib import Path
from ev_host import run,fullgame,layout,shard,n
from dolly_policy import Policy,options,read
from dolly_acpc import Academic,distribution,visible_history
from acpc_features import features
from copy import deepcopy

assert visible_history(100,[(1,0,1,50,150,0),(0,0,2,200,200,200)],[300,100])==[(1,0,1,0.),(0,0,2,1.)]
assert distribution([1]*8,{1:None},None,[100,100])=={(1,None):1.}
assert set(distribution([1]*8,{0:None,1:None},None,[20000,100]))=={(0,None),(1,None)}
assert distribution([1]*8,{0:None,1:None,3:400},400,[345,205])[(3,400)]==6
assert features((0,51),(1,2,4),1,[1,1],[])==features((51,0),(4,2,1),1,[1,1],[])
assert options((1,None),[100,100],{1:None,3:400},102)=={}
assert options((1,None),[50,50],{1:None,3:400},52)=={2:(2,200)}
assert options((0,None),[10,200],{0:None,1:None,3:400},390)=={1:(1,None)}
if MAIN=='calibrated':
    from calibration import posterior,fitted
    from dolly_policy import interpolate,select
    import numpy as np
    rates=fitted()
    assert posterior(0,0,rates)==.5
    probs=[posterior(48,i,rates) for i in range(49)]
    assert probs[0]<.5<probs[-1] and all(x<=y for x,y in zip(probs,probs[1:]))
    rng=np.random.default_rng(91+shard)
    for j in range(64):
        x=rng.random(46).tolist()
        menu={k:None for k in range(3) if (j+1)&(1<<k)}
        for w,mode in enumerate(('memory','family')):
            assert interpolate(x,menu,w)[0]==select(x,menu,mode,read(mode))[0]
    if n==2:
        aa=Policy(2,'history',mode=MAIN)
        g=fullgame([400,400])
        for i in range(56):
            ids=['D','P1'] if i!=53 else ['P1','D']
            save=deepcopy(aa.snapshot())
            bb=Policy(2,'history',snapshot=save,mode=MAIN)
            args=([400,400],g,ids,'stable')
            replay_seed=(12700000000 if CONFIRM else 11600000000)+i
            assert run(replay_seed,aa,*args)==run(replay_seed,bb,*args)
            assert aa.trials==min(i,48) and aa.weight==bb.weight
            assert aa.snapshot()==bb.snapshot()
        run((12700000060 if CONFIRM else 11600000060),aa,[400,400],g,['D','P2'],'stable')
        assert aa.trials==0 and aa.weight==.5
elif MAIN=='blend':
    from dolly_blend import gate,choose,gate_rows,advice
    assert gate().num_features()==29
    from dolly_policy import select
    import numpy as np
    rng=np.random.default_rng(1+shard)
    for j in range(64):
        x=rng.random(46).tolist()
        menu={k:None for k in range(3) if (j+1)&(1<<k)}
        if not menu:continue
        k,_,(a,b,selected,source)=choose(x,menu)
        assert selected==k and k in (-1,a,b)
        for mode,act in zip(('memory','family'),(a,b)):
            assert act==select(x,menu,mode,read(mode))[0]
else:
    for mode in (MAIN,CONTROL):read(mode)
stats=dict(seats=n,active=0,equivalent=0,stable=0,changing=0)
for kind in ['stable','changing']:
    for j in range(64):
        stacks,ids,_=layout(25*j,940000+shard)
        if n==2 and j%2==0:stacks=[400,400]
        g=fullgame(stacks)
        key=OFFSET+8500000000+1000*shard+int(kind=='changing')*100+j
        a=Policy(n,'audit',mode=MAIN)
        cp=deepcopy(a.snapshot())
        r=run(key,a,stacks,g,ids,kind)
        other=Policy(n,'audit',snapshot=cp,mode=MAIN)
        assert r==run(key,other,stacks,g,ids,kind)
        assert a.vote==other.vote
        assert a.risk==other.risk and a.snapshot()==other.snapshot()
        assert a.seat is None and a.observed
        if n==2 and stacks==[400,400]:
            assert a.supervised and len(a.elicited)==r['decisions']
            stats['active']+=1
        else:
            assert not a.supervised
            control=Academic(n,'audit')
            assert r==run(key,control,stacks,g,ids,kind)
            assert control.risk==a.risk
            stats['equivalent']+=1
        stats[kind]+=1
print(stats)
Path(f'check-{n}.json').write_text(json.dumps(stats))
