"""Independent matched deals with the original three opponent families."""
import csv
from ev_host import fullgame, layout, n, run, shard
from value_arms import ARMS, TRIAL

regime = ('stable', 'changing', 'unseen')[shard//9]
rows = []
for block in range(12):
    players = {k: cls(n, 'paired') for k, cls in ARMS.items()}
    for j in range(250):
        h = 250*block+j
        deal = (2200000000+100000000*TRIAL)+10000*shard+h
        stacks, ids, pattern = layout(h, shard+{1:79200, 2:174120, 3:291240}[TRIAL])
        if j % 25 == 0:
            game = fullgame(stacks)
        bundle = []
        for name, a in players.items():
            result = run(deal, a, stacks, game, ids, regime)
            edits = sum(r['reason'] != 'unchanged' for r in getattr(a, 'risk', ()))
            assert a.seat is None and a.count == j+1
            if name in ('single', 'downside', 'ev'):
                assert edits <= 1
            if name in ('single', 'value', 'risk', 'call', 'raw'):
                assert len(a.risk) == result['decisions']
            bundle.append(dict(deal=deal, arm=name, regime=regime, n=n, block=block,
                               pattern=pattern, changes=edits, **result))
        assert len({(r['deck'], r['seat'], r['depth']) for r in bundle}) == 1
        rows.extend(bundle)
    print('block', block, len(rows), flush=True)
with open(f'panel-{shard}.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
