"""Read-only replay. After a divergence, only the logged policy continues."""
import csv
import json
from collections import Counter
from pathlib import Path
from poker_lab.slumbot import SLUMBOT_SPEC, encode_action, state_from_response
from dolly_value import Value, RiskValue
from value_arms import TRIAL
from value_bridge import make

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
    shadow = make('value', name)
    for i, hand in enumerate(data['hands']):
        p = hand['seat']
        assert hand['hand'] == i
        shadow.bot = (Value if TRIAL == 1 else RiskValue)(2, name, snapshot=logged.bot.snapshot())
        for a in (logged, shadow):
            a.start(p, SLUMBOT_SPEC)
        diff = None
        entry = dict(batch=batch, hand=i, seat=p, logged_bb=hand['bb'],
                     old_open='', new_open='', street='', old='', new='', fold_delta='')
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
            if new != old:
                diff = j
                entry.update(street=state.street, old=old, new=new)
                if new == 'f':
                    entry['fold_delta'] = -state._contributions[p]/SLUMBOT_SPEC.big_blind - hand['bb']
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
Path('shadow.json').write_text(json.dumps(summary, indent=2))
print(summary)
