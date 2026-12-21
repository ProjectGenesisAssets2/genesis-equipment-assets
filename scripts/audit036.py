"""Reconcile server results with committed chips, seat and observed history."""
from pathlib import Path
from selector030 import Selector
import json,re,statistics
def stats(h):
    x=[r['winnings_chips'] for r in h]
    return dict(n=len(x),net=sum(x),gains=sum(max(v,0) for v in x),losses=sum(max(-v,0) for v in x),
        wins=sum(v>0 for v in x),ties=x.count(0),lost=sum(v<0 for v in x),busts=x.count(-20000),full_wins=x.count(20000))

def audit(batch):
    data=json.loads(Path(f'trial036-{batch}/hands.json').read_text())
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
import hashlib,math
trials=[]
for b,(hands,_,_) in enumerate(sessions):
    for h in hands:
        turn=[a for a in h['decisions'] if a['changed'] and len(a['view']['board'])==4 and not a['turn_check']]
        arm=h['random_turn']
        if not turn:
            assert arm is None
            continue
        raw=repr(('Dolly026','random-turn036',f'turn036-{b}',h['hand'])).encode()
        assert arm==int.from_bytes(hashlib.sha256(raw).digest()[:8],'big')%2
        assert turn[0]['sent'][0]==('b' if arm else 'k')
        history=turn[0]['view']['action'].split('/')
        assert len(history) in (2,3)
        sunk=0
        for street,seq in enumerate(history[:2]):
            paid=[100,50] if street==0 else [0,0]
            p=int(street==0)
            for action in re.findall('b[0-9]+|[ckf]',seq):
                if action.startswith('b'):paid[p]=int(action[1:])
                elif action=='c':paid[p]=max(paid)
                p=1-p
            assert paid[0]==paid[1]
            sunk+=paid[0]
        if len(history)==3:assert history[2] in ('','k')
        value=(h['winnings_chips']+sunk)/100
        trials.append([b,h['client_pos'],arm,value,h['winnings_chips']/100,sunk/100])
def compare(rows):
    groups=[[v[3] for v in rows if v[2]==a] for a in (0,1)]
    mu=[statistics.mean(g) for g in groups]
    gap=mu[1]-mu[0]
    # Session cluster sandwich for unadjusted difference of means, G=5.
    scores=[sum((v[3]-mu[v[2]])*(2*v[2]-1)/len(groups[v[2]]) for v in rows if v[0]==b) for b in range(5)]
    err=2.7764451*math.sqrt(1.25*sum(s*s for s in scores))
    return dict(counts=list(map(len,groups)),incremental=mu,bet_minus_check=[gap,gap-err,gap+err],
        net=[sum(v[4] for v in rows if v[2]==a) for a in (0,1)])
d['randomized']=compare(trials)
d['seat_exploratory']=[compare([v for v in trials if v[1]==s]) for s in (0,1)]
d['by_block']=[[len([v for v in trials if v[0]==b and v[2]==a]) for a in (0,1)] for b in range(5)]
print(d)
Path('trial036.json').write_text(json.dumps(d,indent=2))
