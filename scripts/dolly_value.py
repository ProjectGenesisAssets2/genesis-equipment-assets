"""One fitted chip-value policy for 2 to 10 seats, with a shared passive anchor."""
import json
import math
from functools import lru_cache
from pathlib import Path

from dolly_ev import Dolly076, encode, options, predict


@lru_cache(maxsize=1)
def weights():
    return json.loads(Path('value-model.json').read_text())


def scale(x, move):
    # Units of pot after calling. The maximum raise covers the remaining
    # effective stack, so its training label is normalized by a larger amount.
    return 1 + x[15] if move == 3 else 1


def estimate(model, x, moves):
    assert 1 in moves
    out = {1: (0.,) * model['groups']}
    for move in moves:
        if move != 1:
            out[move] = tuple(scale(x, move) * predict(head, x)
                              for head in model['heads'][str(move)])
    return out


def contrasts(x, values):
    # Difference of predictions within each training split keeps covariance.
    base = x[0]
    result = {base: (0., 0., 0.)}
    for action, preds in values.items():
        if action == base:
            continue
        diffs = [a-b for a, b in zip(preds, values[base], strict=True)]
        mu = sum(diffs) / len(diffs)
        sd = math.sqrt(sum((d-mu)**2 for d in diffs) / (len(diffs)-1))
        result[action] = mu, sd, int(action == 3) * x[15]
    return result


def select(values, penalty, exposure):
    # Relative to keeping the proposal. Charge additional uncertainty when
    # initiating a shove. No tax on losses already incurred or on calling.
    return max(values, key=lambda m: values[m][0] - penalty*values[m][1]
               - exposure*values[m][2])


class Value(Dolly076):
    predict_ev = True
    parameters = staticmethod(weights)

    def start(self, *args):
        super().start(*args)
        self.risk = []

    def reviewed(self, h, b, f, c, targets, hist, minimum=None, public_events=()):
        base = super().action(h, b, f, c, list(targets), hist)
        moves = options(self.seat, self.stacks, c, f, targets, minimum)
        x = encode(self, h, b, f, c, hist, public_events, base)
        model = self.parameters()
        values = contrasts(x, estimate(model, x, moves))
        chosen = select(values, model['penalty'], model['exposure'])
        self.risk.append(dict(street=len(b), base=base, slot=chosen,
                              target=moves[chosen], advantage=values[chosen][0],
                              disagreement=values[chosen][1],
                              reason='value' if chosen != base else 'unchanged'))
        return chosen, moves[chosen]


@lru_cache(maxsize=1)
def risk_weights():
    return json.loads(Path('value-risk.json').read_text())


class RiskValue(Value):
    """Same policy and menus, paired loss-sensitive training objective."""
    parameters = staticmethod(risk_weights)
