"""008: bounded end-to-end learning with a separate diagnostic deal domain."""
import csv
import hashlib
import json
import math
import os
import pathlib
import random
import time

import numpy as np
import pyspiel
import torch
from open_spiel.python.pytorch import deep_cfr as dc
from dolly2_solver import DollySolver,valid_batch

OUT=pathlib.Path('evidence');OUT.mkdir(exist_ok=True)
torch.set_num_threads(1);torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)


def game_for(n):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
        stack=' '.join(['400']*n),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
        numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
        numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))


def seed(domain,pair,seat=0):
    return int.from_bytes(hashlib.sha256(f'dolly2-008:{domain}:{pair}:{seat}'.encode()).digest()[:8],'big')


def digest(net):
    h=hashlib.sha256()
    for k,v in net.state_dict().items():
        assert torch.isfinite(v).all()
        h.update(k.encode());h.update(v.detach().numpy().tobytes())
    return h.hexdigest()


def ci(x):
    x=np.asarray(x,float);mu=float(x.mean());se=float(x.std(ddof=1)/math.sqrt(len(x)))
    return [mu-1.96*se,mu+1.96*se]


def smoke():
    # This regression covers the previously inactive full-batch bugs.
    exp=dc.AdvantageMemory(np.array([0.],np.float32),np.array([0]),np.array([0.],np.float32))
    b=dc.ReservoirBuffer.init(32,exp)
    for i in range(16):b.append(dc.AdvantageMemory(np.array([i],np.float32),np.array([i]),np.array([10*i],np.float32)))
    s=valid_batch(b,None)
    assert len(s.info_state)==16
    np.testing.assert_array_equal(s.advantage,s.info_state*10)
    np.testing.assert_array_equal(s.iteration,s.info_state)
    rows=[]
    for n in range(2,11):
        g=game_for(n)
        solver=DollySolver(g,enriched=True,abstract_cards=True,equity_samples=16,
            num_iterations=4,num_traversals=4,memory_capacity=2048,
            batch_size_advantage=None,batch_size_strategy=None,
            advantage_network_train_steps=4,policy_network_train_steps=16,
            seed=818900+n,learning_rate=1e-3)
        before=digest(solver._policy_network);net,losses,ploss=solver.solve()
        assert math.isfinite(ploss) and digest(net)!=before
        rng=np.random.default_rng(89000+n);checks=0
        for i in range(16):
            st=g.new_initial_state();moves=0
            while not st.is_terminal():
                if st.is_chance_node():
                    aa,pp=zip(*st.chance_outcomes());action=int(rng.choice(aa,p=pp))
                else:
                    p=solver.action_probabilities(st)
                    assert set(p)==set(st.legal_actions()) and abs(sum(p.values())-1)<1e-7
                    assert all(v>=0 and math.isfinite(v) for v in p.values())
                    action=int(rng.choice(list(p),p=list(p.values())));checks+=1
                st.apply_action(action);moves+=1;assert moves<250
            assert abs(sum(st.returns()))<1e-7
        rows.append(dict(players=n,trained_separately=True,iterations=4,legal_decisions=checks,
                         strategy_loss=ploss,model_hash=digest(net)))
        print('SMOKE '+json.dumps(rows[-1]),flush=True)
    report=dict(fullbatch_alignment_and_length=True,tables=rows,
                limitation='Execution compatibility only: 4 iterations cannot establish playing strength.')
    (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print('SOLVER_SMOKE_RESULT '+json.dumps(report),flush=True)


def trial():
    replica=int(os.environ['REPLICA']);kind=os.environ['KIND'];sd=918200+replica
    random.seed(sd);np.random.seed(sd);torch.manual_seed(sd)
    g=game_for(2)
    opts=dict(policy_network_layers=(128,128),advantage_network_layers=(128,128),
              num_iterations=200,num_traversals=64,learning_rate=1e-3,
              batch_size_advantage=128,batch_size_strategy=128,memory_capacity=20000,
              policy_network_train_steps=1024,advantage_network_train_steps=64,
              seed=sd,device='cpu')
    solver=DollySolver(g,enriched=kind=='equity',abstract_cards=kind=='equity',equity_samples=64,**opts)
    start=time.monotonic()
    net,losses,ploss=solver.solve();net.eval()
    training_seconds=time.monotonic()-start;mh=digest(net)
    print('CANDIDATE_TRAINED '+json.dumps(dict(kind=kind,replica=replica,seconds=training_seconds,model_hash=mh)),flush=True)
    rows=[]
    # Separate diagnostic from all datasets 003--007. Shared deals across
    # seeds/variants require clustering by deal when aggregating results.
    for pair in range(2048):
        for seat in range(2):
            chance=np.random.default_rng(seed('chance',pair));actors=[np.random.default_rng(seed('actor',pair,j)) for j in range(2)]
            st=g.new_initial_state();moves=0;trace=[]
            while not st.is_terminal():
                if st.is_chance_node():
                    aa,pp=zip(*sorted(st.chance_outcomes()));a=int(chance.choice(aa,p=pp));trace.append(a)
                else:
                    p=st.current_player();legal=st.legal_actions()
                    probs=solver.action_probabilities(st) if p==seat else {a:1/len(legal) for a in legal}
                    assert set(probs)==set(legal) and abs(sum(probs.values())-1)<1e-7
                    a=int(actors[p].choice(list(probs),p=list(probs.values())))
                st.apply_action(a);moves+=1;assert moves<250
            ret=st.returns();assert abs(sum(ret))<1e-7
            rows.append(dict(pair=pair,seat=seat,deck_seed=seed('chance',pair),net_bb=ret[seat]/2,
                             chance_trace=';'.join(map(str,trace))))
        if (pair+1)%512==0:print('EVAL_PROGRESS '+str(pair+1),flush=True)
    assert digest(net)==mh
    v=np.array([r['net_bb'] for r in rows]).reshape(-1,2)
    gains=float(np.maximum(v,0).sum());losses=float(-np.minimum(v,0).sum())
    report=dict(kind=kind,replica=replica,seed=sd,options=opts,training_seconds=training_seconds,
                model_hash=mh,strategy_loss=ploss,hands=len(rows),independent_deals=2048,
                net_bb=float(v.sum()),bb100=float(v.mean()*100),bb100_ci95=ci(v.mean(axis=1)*100),
                gross_gains_bb=gains,gross_losses_bb=losses,ratio=gains/losses,
                acceptance=False,limitations='Uniform legal synthetic opponent only. No P02 test. Six runs share 2048 deals; do not count them as six independent deal sets. No model export or production integration.')
    with (OUT/'hands.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print('CANDIDATE_RESULT '+json.dumps(report),flush=True)


if os.environ.get('MODE')=='smoke':smoke()
else:trial()
