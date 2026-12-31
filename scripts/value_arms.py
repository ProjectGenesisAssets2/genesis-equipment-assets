"""Policy registry for the fixed comparison. Single is an ablation only."""
import os
from dolly_call import CallValue, RawCall
from dolly076 import Dolly076
from dolly_ev import Downside, DollyEV
from dolly_final import DollyFinal
from dolly_value import Value, RiskValue


class Single(Value):
    def reviewed(self, h, b, f, c, targets, hist, minimum=None, public_events=()):
        if any(r['reason'] != 'unchanged' for r in self.risk):
            m = self.action(h, b, f, c, list(targets), hist)
            self.risk.append(dict(street=len(b), base=m, slot=m, target=targets[m],
                                  reason='unchanged'))
            return m, targets[m]
        return super().reviewed(h, b, f, c, targets, hist, minimum, public_events)


ORIGINAL = {'value': Value, 'single': Single, 'downside': Downside,
        'ev': DollyEV, 'final': DollyFinal, '076': Dolly076}

SECOND = {'risk': RiskValue, 'value': Value, 'downside': Downside,
        'ev': DollyEV, 'final': DollyFinal, '076': Dolly076}

TRIAL = int(os.environ.get('VALUE_TRIAL', '1'))
THIRD = {'call': CallValue, 'raw': RawCall, 'value': Value, 'downside': Downside,
         'ev': DollyEV, 'final': DollyFinal, '076': Dolly076}
ARMS = {1: ORIGINAL, 2: SECOND, 3: THIRD}[TRIAL]
