"""Mirror each deck against a fixed external model or the historical Final."""
import csv
import hashlib
import os
from pathlib import Path
from copy import deepcopy
from poker_lab.game import Action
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


def finish(s, player, opp, move, deal):
    s.apply_action(move)
    step = 0
    while not s.is_terminal():
        if s.current_player() == 1:
            s.apply_action(player.act(s))
        elif opp is not None:
            s.apply_action(opp.act(s))
        else:
            seed = int.from_bytes(hashlib.sha256(f'open/{deal}/{step}'.encode()).digest()[:4], 'big')
            rival.reset(seed)
            s.apply_slot(int(rival.act(s.observe())))
            step += 1
    net = s.returns()
    assert abs(sum(net)) < 1e-6 and abs(net[1]) <= spec.stack
    player.finish(net[1], events=s.history)
    if opp is not None:
        opp.finish(net[0], events=s.history)
    return net[1]/spec.big_blind


rows = []
for block in range(5):
    agent = make('downside', 'matched')
    opp = make('final', 'matched') if match == 'duel' else None
    for h in range(100):
        deal = (1600000000 if match == 'holdem' else 1610000000)+batch*500+block*100+h
        initial = HoldemState.new(deal, spec)
        digest = hashlib.sha256(bytes(initial.deck)).hexdigest()
        assert initial.current_player() == 1
        agent.start(1, spec)
        if opp is not None:
            opp.start(0, spec)
        move = agent.act(initial)
        eligible = move.kind == 'call'
        # Counterfactuals can never update the historical player or opponent.
        counter = {}
        if eligible:
            for key, alt in [('fold', Action('fold')), ('two', Action('raise_to', 4)),
                             ('three', Action('raise_to', 6))]:
                counter[key] = finish(initial.clone(), deepcopy(agent), deepcopy(opp), alt, deal)
            assert counter['fold'] == -.5
        base = finish(initial.clone(), agent, opp, move, deal)
        if not eligible:
            counter = dict(fold=base, two=base, three=base)
        rows.append(dict(deal=deal, deck=digest, block=batch*5+block, eligible=int(eligible),
                         base=base, **counter))
    print('block', block, len(rows), flush=True)
assert len(rows) == 500
with open(f'{match}-{batch}.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
