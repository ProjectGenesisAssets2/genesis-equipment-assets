"""Policy registry for the fixed comparison. Single is an ablation only."""
from dolly076 import Dolly076
from dolly_ev import Downside, DollyEV
from dolly_final import DollyFinal
from dolly_value import Value


class Single(Value):
    def reviewed(self, h, b, f, c, targets, hist, minimum=None, public_events=()):
        if any(r['reason'] != 'unchanged' for r in self.risk):
            m = self.action(h, b, f, c, list(targets), hist)
            self.risk.append(dict(street=len(b), base=m, slot=m, target=targets[m],
                                  reason='unchanged'))
            return m, targets[m]
        return super().reviewed(h, b, f, c, targets, hist, minimum, public_events)


ARMS = {'value': Value, 'single': Single, 'downside': Downside,
        'ev': DollyEV, 'final': DollyFinal, '076': Dolly076}
