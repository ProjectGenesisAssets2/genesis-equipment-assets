"""Paired one-step alternatives under pressure. No external game logs enter training."""
import os
batch = int(os.environ['BATCH'])
os.environ['SHARD'] = str(max(0, batch - 11))
import copy
import json
import math
import random
from pathlib import Path
from ev_host import Dolly076, equity_features, fullgame, layout, n, run


def opponent(i, uid, count, p, h, b, c, f, stacks, events, menu, minimum):
    # Fixed for a block, deliberately heterogeneous. The policy sees only actions.
    style = random.Random(f'value-style/{uid}/{i // 250}')
    aggression = style.uniform(.36, .92)
    tightness = style.uniform(-.08, .08)
    bluff = style.uniform(.05, .35)
    rng = random.Random(f'value-opp/{uid}/{i}/{count}')
    frequency, proceed, sizing = rng.random(), rng.random(), rng.random()
    k = n - 1 - len(f)
    equity = float(equity_features(h, b, k, 80)[0])
    call_to = min(stacks[p], max(c))
    price = call_to - c[p]
    pool = sum(min(v, call_to) for v in c) + price
    odds = price / pool
    # Relative hand strength and price influence both bluffing and value ranges.
    raises = sum(e[1] == len(b) and e[2] >= 2 for e in events)
    pressure = math.log1p(price / max(1, pool - 2 * price))
    strength = equity * (k + 1) / 2
    value = 1 / (1 + math.exp(-13 * (strength - .68 - .07*raises)))
    polar = value + (1 - value) * bluff * (1 - equity)
    if not b and not raises:
        polar = 1 / (1 + math.exp(-13 * (strength - .40)))
    if minimum is not None and frequency < aggression * polar / (1 + raises):
        fraction = (.33, .5, .75, 1., 1.5)[int(5 * sizing)]
        target = min(menu[3], max(minimum, max(c) + round(pool * fraction)))
        return (3 if target == menu[3] else 2), target
    if price and 0 in menu:
        required = odds + tightness + .075 * pressure + .045 * raises
        if proceed > 1 / (1 + math.exp(-16 * (equity - required))):
            return 0, None
    return 1, None


def generate():
    records = []
    for block in range(8):
        player = Dolly076(n, 'train')
        for j in range(250):
            h = 250 * block + j
            deal = 1200000000 + 10000 * batch + h
            stacks, ids, _ = layout(h, batch + 84000)
            if batch < 8:
                stacks = [400] * n
            if j % 25 == 0:
                game = fullgame(stacks)
            before = copy.deepcopy(player)
            observed = []
            result = run(deal, player, stacks, game, ids, opponent, observed)
            for idx, (x, menu, sunk) in enumerate(observed, 1):
                base = x[0]
                returns = {base: result['bb']}
                for action, target in menu.items():
                    if action == base:
                        continue
                    if action == 0:
                        returns[0] = -sunk / 2
                        continue
                    alt = run(deal, copy.deepcopy(before), stacks, game, ids, opponent,
                              override=(idx, action, target))
                    assert alt['deck'] == result['deck']
                    returns[action] = alt['bb']
                records.append([deal, idx, x, returns])
        print(batch, n, block, len(records), flush=True)
    Path(f'value-train-{batch}.json').write_text(json.dumps(records, allow_nan=False))


if __name__ == '__main__':
    generate()
