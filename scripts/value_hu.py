"""Mirror each deck against a fixed external model or the historical Final."""
import csv
import hashlib
import os
from pathlib import Path
from value_arms import TRIAL
import torch
from poker_lab.game import HoldemState, GameSpec
from poker_lab.agents import load_agent
from value_bridge import make, ARMS

torch.set_num_threads(1)
batch = int(os.environ['BATCH'])
match = os.environ['MATCH']
assert match in ('holdem', 'duel')
spec = GameSpec(stack=400, small_blind=1, big_blind=2)
if match == 'holdem':
    path = Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
    assert hashlib.sha256(path.read_bytes()).hexdigest() == 'd3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
    rival = load_agent(str(path))

rows = []
for block in range(5):
    players = {(arm, p): make(arm, 'matched') for arm in ARMS for p in (0, 1)}
    opponents = {key: make('final', 'matched') for key in players} if match == 'duel' else {}
    for h in range(100):
        deal = (351000000 if match == 'holdem' else 362000000)+batch*500+block*100+h
        if TRIAL == 2:
            deal += 30000000
        initial = HoldemState.new(1100000000+deal, spec)
        digest = hashlib.sha256(bytes(initial.deck)).hexdigest()
        for p in (0, 1):
            for arm in ARMS:
                a = players[arm, p]
                s = initial.clone()
                assert s.deck == initial.deck
                a.start(p, spec)
                if opponents:
                    opp = opponents[arm, p]
                    opp.start(1-p, spec)
                step = actions = jams = 0
                opening = 'bb'
                while not s.is_terminal():
                    if s.current_player() == p:
                        move = a.act(s)
                        if p == 1 and actions == 0:
                            opening = str(move.amount) if move.kind == 'raise_to' else move.kind
                        jams += int(move.kind == 'raise_to' and move.amount+s._street_start[p] == spec.stack)
                        s.apply_action(move)
                        actions += 1
                    elif opponents:
                        s.apply_action(opp.act(s))
                    else:
                        seed = int.from_bytes(hashlib.sha256(f'value/{deal}/{p}/{step}'.encode()).digest()[:4], 'big')
                        rival.reset(seed)
                        s.apply_slot(int(rival.act(s.observe())))
                        step += 1
                net = s.returns()
                assert abs(sum(net)) < 1e-6 and abs(net[p]) <= spec.stack
                a.finish(net[p], events=s.history)
                if opponents:
                    opp.finish(net[1-p], events=s.history)
                bb = net[p]/spec.big_blind
                edits = sum(e['reason'] != 'unchanged' for e in getattr(a.bot, 'risk', ()))
                rows.append(dict(deal=deal, seat=p, deck=digest, arm=arm, bb=bb,
                                 block=5*batch+block, changes=edits, jam=jams, decisions=actions,
                                 integer_bb=bb, loss_stack=int(bb == -200), opening=opening))
    print('block', block, len(rows), flush=True)
assert len(rows) == 1000*len(ARMS)
with open(f'{match}-{batch}.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
