"""Estimate the remaining chip value of paying relative to stopping now."""
from functools import lru_cache
import json
from pathlib import Path
from statistics import mean, stdev
from dolly_ev import Downside, encode, predict


@lru_cache(maxsize=1)
def estimates():
    return json.loads(Path('value-call.json').read_text())


class CallValue(Downside):
    collecting = False
    use_disagreement = True

    def start(self, *args):
        super().start(*args)
        self.calls = []

    def reviewed(self, h, b, f, c, targets, hist, minimum=None, public_events=()):
        prior_change = self.deviated
        move, target = super().reviewed(h, b, f, c, targets, hist, minimum, public_events)
        p = self.seat
        if move != 1 or 0 not in targets or max(c) <= c[p]:
            return move, target
        base = self.risk[-1]['base']
        x = encode(self, h, b, f, c, hist, public_events, base)
        x.extend([int(prior_change), int(self.deviated),
                  sum(t[0] == p and t[2] == 1 for t in public_events),
                  sum(t[0] == p and t[2] >= 2 for t in public_events)])
        self.calls.append(x)
        if self.collecting:
            return move, target
        model = estimates()
        values = [predict(head, x) for head in model['heads']]
        upper = mean(values) + (model['penalty'] if self.use_disagreement else 0.)*stdev(values)
        if upper < 0:
            self.risk[-1].update(slot=0, target=None, reason='call_value', upper=upper)
            return 0, None
        return move, target


class RecordCalls(CallValue):
    collecting = True


class RawCall(CallValue):
    """Ablation only. Isolate whether disagreement suppresses useful changes."""
    use_disagreement = False
