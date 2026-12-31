"""Read-only replay. After a divergence, only the logged policy continues."""
import csv
import json
from collections import Counter
from pathlib import Path
from poker_lab.slumbot import SLUMBOT_SPEC, encode_action, state_from_response
from dolly21 import Robust21 as Dolly21
from value_bridge import make
import re

def public_events(action):
    # Only completed, public betting strings are used to update next-hand memory.
    bb=SLUMBOT_SPEC.big_blind
    paid=[bb,bb//2]
    history=[]
    for st,sequence in enumerate(action.split('/')):
        if not sequence:continue
        p=int(st==0)
        offset=max(paid) if st else 0
        tokens=re.findall(r'b[0-9]+|[kcf]',sequence)
        assert ''.join(tokens)==sequence
        for token in tokens:
            peak=max(paid)
            pot=sum(paid)
            curr=paid[p]
            if token.startswith('b'):
                paid[p]=offset+int(token[1:])
                slot=3 if paid[p]==SLUMBOT_SPEC.stack else 2
                assert peak<paid[p]<=SLUMBOT_SPEC.stack
            elif token=='f':
                slot=0
            else:
                slot=1
                paid[p]=peak
            history.append((p,(0,3,4,5)[st],slot,paid[p]-curr,pot,max(0,paid[p]-peak)))
            p=1-p
    return history

seen = set()
rows = []
counts = Counter()
for folder in sorted(Path('.').glob('slumbot-ev-*')):
    if not folder.is_dir():
        continue
    data = json.loads((folder/'slumbot-ev.json').read_text())
    batch = data['batch']
    assert batch not in seen and data['verified'] and data['version'] == 'downside'
    seen.add(batch)
    assert len(data['hands']) == 100
    name = 'slumbot-ev-'+str(batch)
    logged = make('downside', name)
    shadow = make('downside', name)
    frequencies={}
    for i, hand in enumerate(data['hands']):
        p = hand['seat']
        assert hand['hand'] == i
        shadow.bot = Dolly21(2, name, snapshot=dict(logged.bot.snapshot(),frequencies=frequencies))
        for a in (logged, shadow):
            a.start(p, SLUMBOT_SPEC)
        diff = None
        entry = dict(batch=batch, hand=i, seat=p, logged_bb=hand['bb'],
                     line=int(p==1 and hand['action'].startswith('cb300c')),answer='',old_open='', new_open='', street='', old='', new='', fold_delta='')
        for j, d in enumerate(hand['decisions']):
            state = state_from_response(d['view'])
            facing = state._contributions[p] < max(state._contributions)
            old = encode_action(logged.act(state), facing_bet=facing)
            assert old == d['sent']
            counts['replayed'] += 1
            if diff is not None:
                continue
            new = encode_action(shadow.act(state), facing_bet=facing)
            if p == 1 and j == 0:
                assert not d['view']['action']
                entry.update(old_open=old, new_open=new)
            if entry['line'] and j==1:
                assert old=='c'
                entry['answer']=new
            if new != old:
                diff = j
                entry.update(street=state.street, old=old, new=new)
                if new == 'f':
                    entry['fold_delta'] = -state._contributions[p]/SLUMBOT_SPEC.big_blind - hand['bb']
        shadow.bot.observe_public(public_events(hand['action']))
        frequencies=shadow.bot.frequencies
        logged.finish(hand['bb']*SLUMBOT_SPEC.big_blind, protocol=hand['action'])
        assert logged.bot.risk == hand['risk']
        rows.append(entry)
    if len(seen) % 10 == 0:
        print(len(seen), counts, flush=True)

assert seen == set(range(100)) - {95} and counts['replayed'] == 30397
for key in ('old_open', 'new_open'):
    print(key, Counter(r[key] for r in rows if r['seat'] == 1))
with open('shadow.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
summary = dict(verified=len(rows), decisions=counts['replayed'],
               same_path=sum(r['old']=='' for r in rows),
               first_changed_to_fold=sum(r['new']=='f' for r in rows),
               fold_delta_sum=sum(r['fold_delta'] or 0 for r in rows),
               old_open=Counter(r['old_open'] for r in rows if r['seat']==1),
               new_open=Counter(r['new_open'] for r in rows if r['seat']==1))
assert sum(r['line'] for r in rows)==1537
summary['observed_limp_call']=dict(Counter((r['answer'] or 'different_open') for r in rows if r['line']))
summary['changed_to']=dict(Counter(r['new'] for r in rows if r['new']))
summary['changed_street']=dict(Counter(r['street'] for r in rows if r['new']))
Path('shadow.json').write_text(json.dumps(summary, indent=2))
print(summary)
