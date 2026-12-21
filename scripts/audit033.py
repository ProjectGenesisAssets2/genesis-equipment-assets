"""Reconcile server results with committed chips, seat and observed history."""
from pathlib import Path
from selector030 import Selector
import json,re,statistics
root=Path('live033')
data=json.loads((root/'live033.json').read_text())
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
def stats(h):
    x=[r['winnings_chips'] for r in h]
    return dict(n=len(x),net=sum(x),gains=sum(max(v,0) for v in x),losses=sum(max(-v,0) for v in x),
        wins=sum(v>0 for v in x),ties=x.count(0),lost=sum(v<0 for v in x),busts=x.count(-20000),full_wins=x.count(20000))
out=dict(total=stats(hands),shoves=shoves,decisions=count,bb100=data['stats']['bb_per_100'],
    server_hand_ci=data['stats']['ci95_bb_per_100'],
    by_seat=[stats([h for h in hands if h['client_pos']==s]) for s in (0,1)],
    by_mode=[stats([h for h in hands if h['key'] and h['arm']==a]) for a in (0,1)],
    other=stats([h for h in hands if not h['key']]),
    blocks=[stats(hands[j:j+50])['net'] for j in range(0,len(hands),50)])
assert abs(out['bb100']-out['total']['net']/len(hands))<1e-7
print(out)
for h in sorted(hands,key=lambda x:abs(x['winnings_chips']),reverse=True)[:5]:
    print(h['hand']+1,h['winnings_chips'],h['action'],h['key'],h['arm'],h['decisions'][-1] if h['decisions'] else None)
(root/'summary.json').write_text(json.dumps(out,indent=2))
from collections import defaultdict
groups=defaultdict(list)
for h in hands:
    if h['decisions'] and h['decisions'][-1]['sent']=='f':
        key='fold_'+str(h['action'].count('/'))
    elif h['action'].endswith('f'):key='opponent_fold'
    else:key='showdown'
    groups[key].append(h)
out['terminal']={k:stats(g) for k,g in groups.items()}
print(out['terminal'])
assert sum(x['net'] for x in out['terminal'].values())==out['total']['net']
(root/'summary.json').write_text(json.dumps(out,indent=2))
out['edits']=sum(d['changed'] for h in hands for d in h['decisions'])
out['edited_hands']=stats([h for h in hands if any(d['changed'] for d in h['decisions'])])
print('edits',out['edits'],out['edited_hands'])
(root/'summary.json').write_text(json.dumps(out,indent=2))
