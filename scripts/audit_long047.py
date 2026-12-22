"""Reconcile server results with committed chips, seat and observed history."""
from pathlib import Path
from selector030 import Selector
import json,re,statistics
def stats(h):
    x=[r['winnings_chips'] for r in h]
    return dict(n=len(x),net=sum(x),gains=sum(max(v,0) for v in x),losses=sum(max(-v,0) for v in x),
        wins=sum(v>0 for v in x),ties=x.count(0),lost=sum(v<0 for v in x),busts=x.count(-20000),full_wins=x.count(20000))

def audit(batch):
    data=json.loads(Path(f'long047-{batch}/hands.json').read_text())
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

assert len(allhands)==1000 and d['total']['net']==sum(nets)
d['edits']=sum(h['edits'] for h in allhands)
d['changed_hands']=sum(h['edits']>0 for h in allhands)
d['scored']=sum(len(h['scores']) for h in allhands)
d['by_showdown']=[stats([h for h in allhands if ('f' not in h['action'])==show]) for show in (False,True)]
d['openings']=sum(h['opening'] for h in allhands)
d['defenses']=sum(h['defense'] for h in allhands)
small=[h for h in allhands if h['client_pos']==1]
import collections
d['first']=dict(collections.Counter(h['decisions'][0]['sent'] for h in small))
d['responses']=dict(collections.Counter(h['decisions'][1]['sent'] for h in small if h['action'].startswith('cb')))
assert sum(h['action'].startswith('cb300f') for h in small)==d['defenses']
print(d)
Path('long047.json').write_text(json.dumps(d,indent=2))
