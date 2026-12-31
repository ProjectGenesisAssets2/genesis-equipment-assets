"""Regress paired alternatives and calibrate on reserved blocks, before testing."""
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from dolly_value import contrasts, predict, scale, select
from ev_fit import export


def collect():
    train, dev = [], []
    sources = {}
    for prefix, count, start, size, cutoff in (
            ('train', 18, 1000000000, 3000, 2250),
            ('value-train', 20, 1200000000, 2000, 1500)):
        for shard in range(count):
            path = Path(f'{prefix}-{shard}.json')
            raw = path.read_bytes()
            sources[path.name] = hashlib.sha256(raw).hexdigest()
            first = start + 10000*shard
            seen = defaultdict(list)
            for i, j, x, returns in json.loads(raw):
                assert first <= i < first+size
                assert len(x) == 34 and all(map(math.isfinite, x))
                seen[i].append(j)
                y = {int(m): v for m, v in returns.items()}
                assert 1 in y and x[0] in y
                if 0 in y:
                    assert y[0] == -x[14]
                domain = ('stable' if shard < 9 else 'changing') if prefix == 'train' else (
                    'deep' if shard < 8 else 'mixed')
                split = train if i-first < cutoff else dev
                split.append((i, j, x, y, domain))
            # A player can have no decisions when the table folds around.
            assert all(orders == list(range(1, len(orders)+1)) for orders in seen.values())
            assert {i//250 for i in seen} == set(range(first//250, (first+size)//250))
    Path('sources.json').write_text(json.dumps(sources, indent=2))
    return train, dev


def utility(net, stack):
    # Same loss objective as Downside. Calibrate and evaluate with raw chips.
    return net - min(0., net)**2 / stack


def fit(train, dev):
    groups = 3
    heads = {}
    predictions = [{1: (0.,)*groups} for row in dev]
    for move in (0, 2, 3, 4):
        heads[str(move)] = []
        indices = [k for k, (_, _, x, y, _) in enumerate(dev) if move in y]
        test = np.asarray([dev[k][2] for k in indices])
        for group in range(groups):
            rows = [(x, (utility(y[move], x[17])-utility(y[1], x[17])) / math.expm1(x[12]) / scale(x, move))
                    for i, j, x, y, _ in train
                    if (i % 10000 // 250) % groups == group and move in y]
            X, Y = map(np.asarray, zip(*rows))
            reg = HistGradientBoostingRegressor(max_iter=75, max_leaf_nodes=12,
                learning_rate=.075, min_samples_leaf=100, l2_regularization=5,
                early_stopping=False, random_state=730)
            reg.fit(X, Y)
            head = export(reg)
            heads[str(move)].append(head)
            output = reg.predict(test)
            assert np.allclose([predict(head, x) for x in test[:500]],
                               output[:500], rtol=0, atol=1e-10)
            for k, pred in zip(indices, output, strict=True):
                predictions[k].setdefault(move, []).append(float(pred)*scale(dev[k][2], move))
            print('fit', move, group, len(Y), flush=True)
    return dict(heads=heads, groups=groups, objective='downside', train_states=len(train)), predictions


def tune(dev, predictions):
    # All counterfactual trajectories return to 076. For calibration, score
    # only the first change. Repeated decisions require a fresh online test.
    sequences = defaultdict(list)
    for (i, j, x, y, domain), pred in zip(dev, predictions, strict=True):
        assert set(pred) == set(y)
        sequences[domain, i].append((contrasts(x, pred), x[0], y))
    grid = []
    for penalty in (0., .5, 1., 1.5, 2., 3.):
        for exposure in (0., .01, .03, .06, .12):
            blocks = defaultdict(lambda: defaultdict(float))
            changes = 0
            for (domain, i), seq in sequences.items():
                blocks[domain][i//250] += 0.
                for contrasts_i, base, y in seq:
                    action = select(contrasts_i, penalty, exposure)
                    if action != base:
                        blocks[domain][i//250] += .4*(y[action]-y[base])
                        changes += 1
                        break
            summary = {}
            for domain, values in blocks.items():
                v = list(values.values())
                assert len(v) == dict(stable=27, changing=27, deep=16, mixed=24)[domain]
                summary[domain] = [statistics.mean(v), statistics.stdev(v)/math.sqrt(len(v))]
            criterion = min(mu-se for mu, se in summary.values())
            grid.append(dict(penalty=penalty, exposure=exposure, changes=changes,
                             criterion=criterion, domains=summary))
    Path('risk-dev.json').write_text(json.dumps(grid, indent=2))
    return max(grid, key=lambda r: r['criterion'])


if __name__ == '__main__':
    train, dev = collect()
    model, predictions = fit(train, dev)
    best = tune(dev, predictions)
    print('DEV', len(dev), best)
    model.update(penalty=best['penalty'], exposure=best['exposure'])
    raw = json.dumps(model, allow_nan=False, separators=(',', ':')).encode()
    Path('value-risk.json').write_bytes(raw)
    print('FROZEN', hashlib.sha256(raw).hexdigest(), len(raw))
