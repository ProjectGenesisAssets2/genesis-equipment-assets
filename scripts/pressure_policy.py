"""Pressure after checks and versus a first bet. No access to the dealer or to opponent IDs as features."""
from dolly_policy import Policy
from acpc_features import cards
from pressure_features import observation,features,context
from functools import lru_cache
from pathlib import Path
from math import exp,isfinite
import json

@lru_cache(1)
def model():
    return json.loads((Path(__file__).resolve().parents[1]/'research/dolly-pressure/model.json').read_text())

def estimate(x,kind):
    def head(name):
        return sum(a*b for a,b in zip(x,model()[name],strict=True))
    prob=1/(1+exp(-head('fold')))
    check=0. if kind=='face' else max(0.,head('check'))
    assert isfinite(check) and 0<=prob<=1
    return prob,check

def quote(prob,reference,risk,pot):
    # Fold wins the current pot. Loss on resistance is modeled as the extra
    # commitment. Downstream play can both recover and lose additional chips.
    return prob-(1-prob)*risk/pot-reference

class Pressure(Policy):
    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot,mode='calibrated')
        self.late_pressure_memory=(snapshot or {}).get('pressure_history',{})
    def snapshot(self):
        return dict(super().snapshot(),pressure_history={k:[v[:] for v in q] for k,q in self.late_pressure_memory.items()})
    def start(self,*args):
        super().start(*args)
        self.late_pressure_trace=[]
        if self.supervised:
            uid=self.ids[1-self.seat]
            self.late_pressure_memory={uid:self.late_pressure_memory.get(uid,[])}
        else:self.late_pressure_memory={}
    def observe_public(self,events):
        super().observe_public(events)
        if self.supervised:
            uid=self.ids[1-self.seat]
            result=observation(self.seat,[e[:3] for e in events])
            self.late_pressure_memory[uid]=(self.late_pressure_memory[uid]+[result])[-48:]
    def supported_raise(self,risk,pot):
        return True
    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        base=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if not self.supervised or len(b)<4 or minimum is None or 3 not in targets:return base
        high=max(c)
        paid=c[self.seat]
        need=high-paid
        if base[0]!=(0 if need else 1):return base
        kind=context(len(b),public_events,need)
        if kind is None:return base
        # Half the pot after calling, plus the call. Never create an all-in.
        target=2*high
        if not minimum<=target<targets[3]:return base
        e=cards(tuple(sorted(h)),tuple(sorted(b)))[5]
        x=features(self.late_pressure_memory[self.ids[1-self.seat]],len(b),kind,sum(c)/self.bb,need/self.bb,e,self.seat)
        prob,reference=estimate(x,kind)
        edge=quote(prob,reference,target-paid,sum(c))
        if edge<=0:return base
        if need and not self.supported_raise(target-paid,sum(c)):return base
        self.late_pressure_trace.append([len(public_events),len(b),kind,base[0],target,paid,
                              round(prob,6),round(reference,6),round(edge,6)])
        self.risk[-1].update(reason='pressure',proposal=base,slot=2,target=target)
        return 2,target
