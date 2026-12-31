"""Focused checks for legal menus, paired differences and deterministic replay."""
from dolly_value import RiskValue as Value, contrasts, scale, select, risk_weights as weights
from ev_host import fullgame, layout, n, run, shard

x = [0.] * 34
x[0] = 1
x[15] = 99.
assert scale(x, 3) == 100 and scale(x, 2) == 1
assert select({1: (0, 0, 0), 3: (1, 0, 99)}, 1, .02) == 1
x[0] = 2
d = contrasts(x, {2: (3, 4, 5), 1: (0, 0, 0), 4: (4, 5, 6)})
assert d[4] == (1., 0., 0.) and select(d, 1, 0) == 4
assert select({2: (0, 0, 0), 1: (0, 0, 0)}, 1, 0) == 2
assert weights()['groups'] == 3

for h in range(15):
    stacks, ids, _ = layout(25*h, 72100+shard)
    game = fullgame(stacks)

    def replay():
        a = Value(n, 'check')
        row = run(3200000000 + 100*shard + h, a, stacks, game, ids, 'unseen')
        assert a.seat is None and len(a.risk) == row['decisions']
        return row, a.risk

    assert replay() == replay()
print('RISK_VALUE_REPLAY_PASS', n)
