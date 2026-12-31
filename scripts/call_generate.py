"""Generate on-policy labels from Downside. HoldemBot and Slumbot are excluded."""
from value_generate import batch, fullgame, layout, n, run, opponent
from dolly_call import RecordCalls
from pathlib import Path
import json

records = []
for block in range(20):
    player = RecordCalls(n, 'train')
    regime = (opponent, 'stable', opponent, 'changing', opponent)[block % 5]
    for j in range(250):
        h = 250*block+j
        deal = 1300000000 + 10000*batch+h
        stacks, ids, _ = layout(h, batch + 178200)
        if batch < 8:
            stacks = [400]*n
        if j % 25 == 0:
            game = fullgame(stacks)
        result = run(deal, player, stacks, game, ids, regime)
        assert player.seat is None
        for x in player.calls:
            assert x[13] > 0 and len(x)==38
        records.append([deal, result['bb'], player.calls])
    print(batch, n, block, len(records), flush=True)
Path(f'calls-{batch}.json').write_text(json.dumps(records, allow_nan=False))
