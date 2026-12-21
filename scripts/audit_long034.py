"""Reconcile server results with committed chips, seat and observed history."""
from pathlib import Path
from selector030 import Selector
import json,re,statistics
def stats(h):
    x=[r['winnings_chips'] for r in h]
    return dict(n=len(x),net=sum(x),gains=sum(max(v,0) for v in x),losses=sum(max(-v,0) for v in x),
        wins=sum(v>0 for v in x),ties=x.count(0),lost=sum(v<0 for v in x),busts=x.count(-20000),full_wins=x.count(20000))

def audit(batch):
    data=json.loads(Path(f'long034-{batch}/hands.json').read_text())
    assert data['batch']==batch and len(data['hands'])==200
    hands=data['hands']
    agent=Selector()
    count=0
    shoves=0
    for i,h in enumerate(hands):
        assert i==h['hand']
        seat=h['client_pos'];v=h['winnings_chips']
        if h['key']:assert h['arm']==agent.choose_key(h['key'])
        agent.observe(h['key'],h['arm'],v/100)
        assert h['memory']['selector']==agent.checkpoint() and h['memory']['index']==i+1
        paid=[0,0];fold=None
        it=iter(h['decisions'])
        for street,history in enumerate(h['action'].split('/')):
            p=int(street==0)
            c=[100,50] if not street else [0,0]
            moves=re.findall('b[0-9]+|[ckf]',history)
            assert ''.join(moves)==history
            for move in moves:
                assert fold is None
                if p==seat:
                    d=next(it);count+=1
                    assert d['sent']==move and d['view']['client_pos']==p
                if move=='f':fold=p
                elif move=='c':c[p]=max(c)
                elif move=='k':assert c[p]==max(c)
                else:
                    c[p]=int(move[1:])
                    if p==seat and c[p]+paid[p]==20000:shoves+=1
                p=1-p
            paid=[x+y for x,y in zip(paid,c)]
        assert next(it,None) is None
        if fold is None:assert v in (-paid[seat],0,paid[1-seat])
        else:assert v==(-paid[seat] if fold==seat else paid[1-seat])
    assert count==data['verified_decisions']

    assert sum(h['winnings_chips'] for h in hands)/200==data['stats']['bb_per_100']
    assert sum(h['client_pos'] for h in hands)==100
    return hands,count,shoves

sessions=[audit(i) for i in range(5)]
allhands=[h for group,_,_ in sessions for h in group]
nets=[stats(g)['net'] for g,_,_ in sessions]
err=2.7764451*statistics.stdev(nets)/(200*5**.5)
m=statistics.mean(nets)/200
d=dict(total=stats(allhands),by_session=nets,by_seat=[stats([h for h in allhands if h['client_pos']==i]) for i in [0,1]],
       verified=sum(c for _,c,_ in sessions),shoves=sum(n for _,_,n in sessions),bb100_ci=[m,m-err,m+err])
d['turn_changes']=stats([h for h in allhands if any(a['changed'] and len(a['view']['board'])==4 for a in h['decisions'])])
d['excluding_full_stacks']=stats([h for h in allhands if abs(h['winnings_chips'])<20000])
print(d)
Path('long034.json').write_text(json.dumps(d,indent=2))
def turn(h):
    return next((a for a in h['decisions'] if a['changed'] and len(a['view']['board'])==4),None)
d['turn_check']=stats([h for h in allhands if turn(h) and turn(h)['turn_check']])
d['turn_bet']=stats([h for h in allhands if turn(h) and not turn(h)['turn_check']])
assert d['turn_check']['net']+d['turn_bet']['net']==d['turn_changes']['net']
assert sum(d['by_session'])==d['total']['net'] and d['total']['n']==1000
print(d['turn_check'],d['turn_bet'])
Path('long034.json').write_text(json.dumps(d,indent=2))
