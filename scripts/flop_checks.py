"""Regression on independent seeds. No benchmark selection."""
from flop_policy import Defense, node, design, decide
OFFSET=6000000000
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
line=[(1,0,2,150),(0,0,2,500),(1,0,1,400),(0,3,2,800)]
assert node(100,1,[0,1,2],[1400,600],line)
assert not node(100,0,[0,1,2],[1400,600],line)
assert not node(100,1,[0,1,2],[1400,600],line[:-1])
assert not node(100,1,[0,1,2],[1400,600],line+line[:1])
assert not node(100,1,[0,1,2,3],[1400,600],line)
assert not node(100,1,[0,1,2],[1300,600],line)
assert design((0,51),(1,2,4))==design((51,0),(4,2,1))
assert decide([0.],0,dict(heads=[[[1.,0.],[0.,0.]],[[-1.,0.],[0.,0.]]],margin=0))==0
if n==2:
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
        aa=Defense(2,'history')
        g=fullgame([400,400])
        for i in range(56):
            ids=['D','P1'] if i!=53 else ['P1','D']
            save=deepcopy(aa.snapshot())
            bb=Defense(2,'history',snapshot=save)
            args=([400,400],g,ids,'stable')
            replay_seed=14700000000+i
            assert run(replay_seed,aa,*args)==run(replay_seed,bb,*args)
            assert aa.trials==min(i,48) and aa.weight==bb.weight
            assert aa.snapshot()==bb.snapshot()
        run(14700000060,aa,[400,400],g,['D','P2'],'stable')
        assert aa.trials==0 and aa.weight==.5
stats=dict(seats=n,active=0,equivalent=0,stable=0,changing=0)
for kind in ['stable','changing']:
    for j in range(64):
        stacks,ids,_=layout(25*j,940000+shard)
        if n==2 and j%2==0:stacks=[400,400]
        g=fullgame(stacks)
        key=OFFSET+8500000000+1000*shard+int(kind=='changing')*100+j
        a=Defense(n,'audit')
        cp=deepcopy(a.snapshot())
        r=run(key,a,stacks,g,ids,kind)
        other=Defense(n,'audit',snapshot=cp)
        assert r==run(key,other,stacks,g,ids,kind)
        assert a.vote==other.vote
        assert a.risk==other.risk and a.snapshot()==other.snapshot()
        assert a.seat is None and a.observed
        if n==2 and stacks==[400,400]:
            assert a.supervised and len(a.elicited)==r['decisions']
            stats['active']+=1
        else:
            assert not a.supervised
            control=Policy(n,'audit',mode='calibrated')
            assert r==run(key,control,stacks,g,ids,kind)
            assert control.risk==a.risk
            stats['equivalent']+=1
        stats[kind]+=1
print(stats)
Path(f'check-{n}.json').write_text(json.dumps(stats))
