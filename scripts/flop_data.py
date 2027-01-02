"""Forced-node paired rollout generation. No G5 games enter this stage."""
from g5_match import player,HoldemState,GameSpec,Action
from flop_policy import design,node
from dolly_acpc import model,visible_history
from acpc_features import features
import numpy as np
import os, csv, random, hashlib, time
from copy import deepcopy
from functools import lru_cache

@lru_cache(6000)
def likelihood(h,b,p,c,hist):
    feat=features(h,b,p,c,hist)
    return model().inplace_predict(np.asarray([feat],dtype=np.float32))[0]

def prior(s,p):
    # Evaluate this player's own action probabilities with its own information.
    h=tuple(sorted(s.deck[2*p:2*p+2]))
    b=tuple(sorted(s.deck[4:s._dealt]))
    events=a.public_events(s)
    hist=visible_history(100,events,s._contributions)
    assert p==s.current_player()
    return likelihood(h,b,p,tuple(x/100 for x in s._contributions),tuple(hist))

def roll(s,action,hero,villain):
    r=s.clone()
    r.apply_action(action)
    aa,bb=deepcopy(hero),deepcopy(villain)
    extra=0
    while not r.is_terminal():
        assert len(r.history)<100
        p=r.current_player()
        mv=(aa if p else bb).act(r)
        if p and r.street>=2:
            if mv.kind=='call':extra+=max(r._contributions)-r._contributions[p]
            elif mv.kind=='raise_to':extra+=mv.amount+r._street_start[p]-r._contributions[p]
        r.apply_action(mv)
    net=r.returns()
    assert sum(net)==0 and abs(net[1])<=20000
    return int(net[1])+600,extra

batch=int(os.environ['PART'])
clock=time.monotonic()
spec=GameSpec()
with open(f'roll-{batch}.csv','w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['seed','deck','reach','three','bet','base','call','raise','call_later','raise_later']+['x'+str(k) for k in range(45)])
    for i in range(4000):
        seed=14100000000+batch*10000+i
        s=HoldemState.new(seed,spec)
        a=player('calibrated')
        v=player('acpc')
        a.bot.acpc_seed=seed
        v.bot.acpc_seed=seed+100000000
        a.start(1,spec)
        v.start(0,spec)
        op=prior(s,1)
        s.apply_action(Action('raise_to',200))
        three=float(sum(prior(s,0)[2:]))
        s.apply_action(Action('raise_to',600))
        reach=float(op[3])*float(prior(s,1)[1])
        s.apply_action(Action('call'))
        bet=float(sum(prior(s,0)[2:]))
        s.apply_action(Action('raise_to',800))
        assert node(100,1,s.deck[4:7],s._contributions,a.public_events(s))
        # Advance the two hero preflop random draws and vary public history weight.
        a.bot.mix.random()
        a.bot.mix.random()
        a.bot.weight=float(i%2)
        base=a.act(s).kind
        x=design(s.deck[2:4],s.deck[4:7])
        assert len(x)==45
        q,c=roll(s,Action('call'),a,v)
        r,d=roll(s,Action('raise_to',2200),a,v)
        if i%100==0:assert roll(s,Action('fold'),a,v)==(0,0)
        w.writerow([seed,hashlib.sha256(bytes(s.deck)).hexdigest(),reach,three,bet,base,q,r,c,d,*x])
        if i%500==0:print(batch,i,time.monotonic()-clock,flush=True)
