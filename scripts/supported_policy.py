"""Require empirical support for a raise over a bet. Preserve direct bets."""
from pressure_policy import Pressure,quote
from math import sqrt

def reactions(seat,events):
    wins=tries=0
    for i in range(2,len(events)):
        p,st,reply=events[i][:3]
        prev,earlier=events[i-1],events[i-2]
        if (st and p!=seat and prev[0]==seat and st==prev[1]==earlier[1]
                and prev[2]>=2 and earlier[2]>=2):
            tries+=1
            wins+=int(reply==0)
    return wins,tries

def support(history):
    a=1+sum(v[0] for v in history)
    n=2+sum(v[1] for v in history)
    return a/n-sqrt(a*(n-a)/(n*n*(n+1)))

class Supported(Pressure):
    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot)
        self.raise_records=(snapshot or {}).get('raise_records',{})
    def snapshot(self):
        return dict(super().snapshot(),raise_records={k:list(q) for k,q in self.raise_records.items()})
    def start(self,*args):
        super().start(*args)
        self.withheld=0
        if self.supervised:
            uid=self.ids[1-self.seat]
            self.raise_records={uid:self.raise_records.get(uid,[])}
        else:self.raise_records={}
    def observe_public(self,events):
        super().observe_public(events)
        if self.supervised:
            uid=self.ids[1-self.seat]
            self.raise_records[uid]=(self.raise_records[uid]+[reactions(self.seat,events)])[-48:]
    def supported_raise(self,risk,pot):
        floor=support(self.raise_records[self.ids[1-self.seat]])
        ok=quote(floor,0.,risk,pot)>0
        self.withheld+=int(not ok)
        return ok
