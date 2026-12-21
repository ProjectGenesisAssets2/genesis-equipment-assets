from session034 import Session
from learn026 import HoldemState,spec,SLUMBOT_SPEC,seed,json,adversary
from poker_lab.game import Action

def reject(call):
    try:call()
    except (ValueError,RuntimeError):return
    raise AssertionError('Invalid transition accepted')

a=Session('test')
reject(lambda:a.finish(0))
reject(lambda:Session('other',a.checkpoint()))
n=skips=0
for h in range(500):
    b=Session('test',json.loads(json.dumps(a.checkpoint())))
    a.begin();b.begin()
    reject(a.begin);reject(a.checkpoint)
    seat=h%2
    x,y=[HoldemState.new(1703650000+h,sp) for sp in (spec,SLUMBOT_SPEC)]
    j=0
    while not x.is_terminal():
        if x.current_player()==seat:
            # Clone at decision time and swap an unseen opponent card.
            d=x.to_dict();cards=d['deck'].copy();l=2*(1-seat);k=x._dealt
            cards[l],cards[k]=cards[k],cards[l];d['deck']=cards
            import copy
            probe=copy.deepcopy(a)
            m=a.act(x);p=b.act(y)
            assert probe.act(HoldemState.from_dict(d))==m
            assert m.kind==p.kind and (m.amount or 0)*50==(p.amount or 0)
            x.apply_action(m);y.apply_action(p);n+=1
        else:
            adversary(x,1050000+h,j,1 if h<250 else 4)
            e=x.history[-1]
            y.apply_action(Action('raise_to',50*e['amount']) if e['kind']=='raise_to' else Action(e['kind']))
            j+=1
    assert y.is_terminal() and x.returns()[seat]*50==y.returns()[seat]
    skips+=int(a.skip);assert a.skip==b.skip
    a.finish(x.returns()[seat]/2);b.finish(y.returns()[seat]/100)
    assert a.checkpoint()==b.checkpoint()
assert a.agent.n==500 and skips>0
print("Turn checks",skips)
print('Checked',n,'decisions, 500 hands',a.checkpoint())
