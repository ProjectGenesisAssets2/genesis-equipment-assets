from dolly035 import Dolly
from learn026 import spec,SLUMBOT_SPEC,HoldemState,adversary
from poker_lab.slumbot import state_from_response,encode_action
from table035_game import game_for
from session034 import Session
import random,json,time,numpy as np
from pathlib import Path

def restore(bot):
    return Dolly(bot.players,bot.session_id,json.loads(json.dumps(bot.checkpoint())))
def reject(f):
    try:f()
    except (ValueError,RuntimeError):return
    raise AssertionError('Invalid operation accepted')
reject(lambda:Dolly(11,'bad'))
results={}
for n in range(3,11):
    g=game_for(n);bots=[Dolly(n,str(p)) for p in range(n)]
    reject(lambda:Dolly(n,'other',bots[0].checkpoint()))
    times=[];ties=0;shoves=0
    for i in range(500):
        r=random.Random(f'stress035/{n}/{i}')
        s=g.new_initial_state()
        for p,a in enumerate(bots):a.begin(p)
        f=set()
        while not s.is_terminal():
            if s.is_chance_node():s.apply_action(r.choice(s.legal_actions()));continue
            p=s.current_player()
            x=s.observation_tensor(p)
            h=tuple(j for j,v in enumerate(x[n:n+52]) if v)
            board=tuple(j for j,v in enumerate(x[n+52:n+104]) if v)
            paid=tuple(map(int,x[n+104:]))
            legal=s.legal_actions()
            start=time.perf_counter()
            move=bots[p].decide(h,board,paid=paid,folded=f,legal=legal)
            times.append((time.perf_counter()-start)*1000)
            assert move in legal and p not in f
            if move==0:f.add(p)
            if move==3:shoves+=1
            s.apply_action(move)
        ret=s.returns()
        assert abs(sum(ret))<1e-6 and min(ret)>=-400 and max(ret)<=400*(n-1)
        ties+=sum(v>0 for v in ret)>1
        for p,a in enumerate(bots):a.finish(ret[p]/2)
        if i%50==49:bots=[restore(a) for a in bots]
    results[n]=dict(decisions=len(times),p95_ms=float(np.percentile(times,95)),allin_slots=shoves,split_wins=ties)
    print(n,results[n])
# Test the public protocol boundary against the exact 034 session on the same states.
a=Dolly(2,'hu-check');ref=Session('hu-check')
count=0
for i in range(200):
    seat=i%2
    a.begin(seat);ref.begin()
    s=HoldemState.new(1703800000+i,SLUMBOT_SPEC)
    hist='';j=0
    while not s.is_terminal():
        p=s.current_player();street=s.street
        facing=s._contributions[p]<max(s._contributions)
        if p==seat:
            v=s.public_view(p)
            from dolly2_math_core import CARD_NAMES
            hole=[CARD_NAMES[int(c)] if not isinstance(c,str) else c for c in v['hole_cards']]
            board=[CARD_NAMES[int(c)] if not isinstance(c,str) else c for c in v['board']]
            expected=ref.act(s)
            token=a.decide(hole,board,history=hist)
            assert token==encode_action(expected,facing_bet=facing)
            s.apply_action(expected);count+=1
        else:
            from poker_lab.game import Action
            action=Action('call')
            if not facing and j%3==0 and s._legal()[2] is not None:
                action=Action('raise_to',s._legal()[2]-s._street_start[p])
            token=encode_action(action,facing_bet=facing)
            s.apply_action(action);j+=1
        hist+=token
        if not s.is_terminal() and s.street!=street:hist+='/'
    net=s.returns()[seat]/100
    a.finish(net);ref.finish(net)
    assert a.checkpoint()['memory']==ref.checkpoint()
    a=restore(a)
results[2]=dict(decisions=count)
Path('check035.json').write_text(json.dumps(results))
