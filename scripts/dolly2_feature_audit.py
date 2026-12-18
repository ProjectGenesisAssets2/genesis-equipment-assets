"""007: mathematical core, side pots/privacy, exact-value generalization."""
import hashlib
import json
import os
import pathlib
import random
import time

import eval7
import numpy as np
import pyspiel
import torch
from open_spiel.python.pytorch import deep_cfr as dc
from dolly2_math_core import (CARDS,CARD_NAMES,equity_features,tensor_features,
                            exact_river_equity,showdown_payouts,allin_call_delta)

OUT=pathlib.Path('evidence');OUT.mkdir(exist_ok=True)
torch.set_num_threads(1);torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
START=time.monotonic()


def cards(names):return tuple(CARD_NAMES.index(s) for s in names.split())


def mathematical_checks():
    cases=[([100,200,300],[False]*3,[3,2,1],[300,200,100]),
           ([100,200,300],[False]*3,[1,2,3],[0,0,600]),
           ([100,200,300],[False]*3,[3,3,1],[150,350,100]),
           ([100,200,200],[True,False,False],[9,2,1],[0,500,0]),
           ([100]*10,[False]*10,[2]*10,[100]*10)]
    for c,f,r,expected in cases:
        np.testing.assert_allclose(showdown_payouts(c,f,r),expected,atol=1e-10)
    royal=cards('Ts Js Qs Ks As');hole=cards('2c 3d')
    assert exact_river_equity(hole,royal)==.5
    winhole=cards('As Ks');winboard=cards('Qs Js Ts 2c 3d')
    assert exact_river_equity(winhole,winboard)==1.
    rows=[]
    for n in range(2,11):
        f=equity_features(hole,royal,n-1,64)
        assert abs(f[0]-1/n)<1e-7
        # Board locks a tie; paying 60 into 100-per-opponent yields +40 delta.
        c=[40]+[100]*(n-1)
        result=allin_call_delta(hole,royal,0,c,[False]*n,60,64)
        assert abs(result['mean']-40)<1e-8 and result['standard_error']==0
        rows.append(dict(players=n,tie_share=float(f[0]),call_delta=result['mean']))
    # HU exact formula: equity*(pot_before+call)-call, including own sunk chips.
    ev=allin_call_delta(winhole,winboard,0,[40,100],[False]*2,60,64)
    assert ev['mean']==140
    return dict(sidepot_exact_cases=len(cases),ties_2_to_10=rows,nut_call_delta=ev['mean'])


def engine_and_privacy():
    rng=random.Random(719700)
    results=[]
    for n in range(2,11):
        tests=0;private_checks=0
        for case in range(20):
            stacks=[50+50*((j+case)%5) for j in range(n)]
            params=dict(numPlayers=n,betting='nolimit',stack=' '.join(map(str,stacks)),
                        blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
                        numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',
                        numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa')
            g=pyspiel.load_game('universal_poker',params);s=g.new_initial_state()
            deck=list(range(52));rng.shuffle(deck);dealt=[];history=[]
            while not s.is_terminal():
                if s.is_chance_node():
                    a=deck[len(dealt)];assert a in dict(s.chance_outcomes())
                    dealt.append(a)
                else:
                    p=s.current_player()
                    x=np.asarray(s.information_state_tensor(p),np.float32)
                    # Independently verify card mapping using actual dealt cards.
                    assert set(np.flatnonzero(x[n:n+52]))==set(dealt[2*p:2*p+2])
                    if private_checks<10:
                        # Change an opponent card, replay only the same public actions.
                        j=2*((p+1)%n);replacement=next(c for c in range(52) if c not in dealt)
                        alt=g.new_initial_state()
                        for k,action in enumerate(history):
                            alt.apply_action(replacement if k==j else action)
                        z=np.asarray(alt.information_state_tensor(p),np.float32)
                        np.testing.assert_array_equal(x,z)
                        np.testing.assert_array_equal(tensor_features(x,n,16),tensor_features(z,n,16))
                        assert s.legal_actions()==alt.legal_actions()
                        private_checks+=1
                    a=3 if 3 in s.legal_actions() else 1
                    assert a in s.legal_actions()
                history.append(a);s.apply_action(a)
                assert len(history)<200
            assert len(dealt)==2*n+5
            board=[CARDS[c] for c in dealt[2*n:]]
            ranks=[eval7.evaluate([CARDS[c] for c in dealt[2*j:2*j+2]]+board) for j in range(n)]
            expected=showdown_payouts(stacks,[False]*n,ranks)-stacks
            np.testing.assert_allclose(s.returns(),expected,atol=1e-7)
            tests+=1
        results.append(dict(players=n,unequal_stack_showdowns=tests,hidden_card_mutations=private_checks))
    return results


def frozen_generalization():
    # Reuse the exact 006 dataset; no new self-play, no changed labels/splits.
    source=list(pathlib.Path('frozen').rglob('fixed_holdem_replay.npz'))
    assert len(source)==1, source
    d=np.load(source[0]);x=d['x'];y=d['y']/400;it=d['iteration'];pair=d['pair'];m=d['legal']
    tr=np.flatnonzero(pair%4!=0);te=np.flatnonzero(pair%4==0)
    xx=np.stack([tensor_features(row,2,256) for row in x])
    rows=[]
    for seed in (906100,906101):
        for enriched in (False,True):
            z=xx.copy()
            if not enriched:z[:,-12:]=0 # Same architecture/initialization/control.
            random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
            net=dc.MLP(z.shape[1],[128,128],4,None,seed);net.reset()
            opt=torch.optim.Adam(net.parameters(),lr=1e-3)
            xt=torch.tensor(z);yt=torch.tensor(y);tt=torch.tensor(it,dtype=torch.float32)[:,None]
            rng=np.random.default_rng(600217)
            for step in range(1025):
                if step in (0,64,256,1024):
                    with torch.no_grad():p=net(xt).numpy()
                    row=dict(seed=seed,enriched=enriched,step=step)
                    for label,ix in [('train',tr),('test',te)]:
                        row[label+'_rmse_chips']=float(np.sqrt(np.sum((p[ix]-y[ix])**2*m[ix])/m[ix].sum())*400)
                    rows.append(row);print('FEATURE_FIT '+json.dumps(row),flush=True)
                if step==1024:break
                ids=rng.choice(tr,128,replace=False);opt.zero_grad()
                loss=torch.mean(tt[ids]*(net(xt[ids])-yt[ids])**2)
                loss.backward();opt.step()
    return dict(rows=rows,source_sha256=hashlib.sha256(source[0].read_bytes()).hexdigest(),
                equity_model='256 deterministic samples, uniform unknown opponent, public/own cards only',
                limitation='Same diagnostic split as 006, not a final acceptance set. Targets remain noisy sampled advantages.')


report=dict(experiment='007',math=mathematical_checks())
print('MATH_CORE '+json.dumps(report),flush=True)
report['engine_privacy']=engine_and_privacy()
print('ENGINE_PRIVACY '+json.dumps(report['engine_privacy']),flush=True)
report['features']=frozen_generalization();report['seconds']=time.monotonic()-START
report['limitations']='No policy saved/exported. Functional mathematical primitives only; no multiplayer strategy or P02 strength certification.'
(OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('FEATURE_AUDIT_RESULT '+json.dumps(report),flush=True)
