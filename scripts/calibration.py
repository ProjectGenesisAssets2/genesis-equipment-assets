"""Posterior predictive contrast between two training distributions.
Only previous opportunities to open on the button are counted.
"""
from functools import lru_cache
from math import exp,log,lgamma,log1p
from pathlib import Path
import json

@lru_cache(1)
def fitted():
    return json.loads((Path(__file__).resolve().parents[1]/'research/dolly-calibration/fit.json').read_text())['counts']

def posterior(total,raised,rates):
    assert 0<=raised<=total<=48
    if total==0:return .5
    def likelihood(pair):
        opened,opportunities=pair
        a=opened+.5
        b=opportunities-opened+.5
        return (lgamma(a+raised)-lgamma(a)+lgamma(b+total-raised)-lgamma(b)
                +lgamma(a+b)-lgamma(a+b+total))
    z=likelihood(rates['pool'])-likelihood(rates['mirror'])
    return 1/(1+exp(z))
