"""Independent matched deals with the three historical families and fresh adverse profiles."""
import csv
from ev_host import fullgame, layout, n, run, shard
from d21_arms import ARMS,extra,ROBUST
from d21_arena import Opponent
import random

regime = ('stable', 'changing', 'unseen', 'pressure')[shard//9]
rows = []
for block in range(12):
    players = {k: cls(n, 'paired') for k, cls in ARMS.items()}
    rival=regime
    if regime=='pressure':
        rng=random.Random((270000 if ROBUST else 180000)+100*shard+block)
        # Deliberately separate isolation, second-barrel and call behavior.
        rival=Opponent([rng.random(),[.05,.9][block%2],.95,
                        [.95,.1][block//2%2],[.05,.55,.98][block//4],
                        .6,rng.random(),rng.random()],namespace='stress')
    log=[]
    def record(method):
        def accept(events):
            log[:]=events
            if method is not None:method(events)
        return accept
    for a in players.values():
        a.observe_public=record(getattr(a,'observe_public',None))
    for j in range(250):
        h = 250*block+j
        deal = (4400000000 if ROBUST else 4200000000)+10000*shard+h
        stacks, ids, pattern = layout(h, shard+(920000 if ROBUST else 730000))
        if j % 25 == 0:
            game = fullgame(stacks)
        bundle = []
        for name, a in players.items():
            result = run(deal, a, stacks, game, ids, rival)
            edits = sum(r['reason'] != 'unchanged' for r in getattr(a, 'risk', ()))
            assert a.seat is None and a.count == j+1
            if name in ('single', 'downside', 'ev'):
                assert edits <= 1
            if name in ('value', 'd21', 'blind', 'plain', 'robust'):
                assert len(a.risk) == result['decisions']
            bundle.append(dict(deal=deal, arm=name, regime=regime, n=n, block=block,
                               pattern=pattern, changes=edits, **extra(a,log,result['seat'],n), **result))
        assert len({(r['deck'], r['seat'], r['depth']) for r in bundle}) == 1
        rows.extend(bundle)
    print('block', block, len(rows), flush=True)
with open(f'panel-{shard}.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
