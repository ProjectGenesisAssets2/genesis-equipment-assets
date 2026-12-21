"""Bounded one-step improvement learned from paired rollouts on top of 030."""
from session030 import Session as Original
from learn026 import strength,P,json
from poker_lab.game import Action
import bisect

def alternatives(s,base):
    if base.kind=='raise_to':return None,{}
    b=s.spec.big_blind
    p=s.current_player()
    c=s._contributions
    cost=max(c)-c[p]
    pot=sum(c)+cost
    if pot>20*b or cost>5*b:return None,{}
    q=strength(s,512)
    t=s.street
    bucket=bisect.bisect_right([.40,.48,.56,.62] if not t else [.25,.40,.55,.68],q)
    role=('open' if len(s.history)==0 else 'defend') if not t else ('bet' if cost else 'free')
    k=f'{t}.{role}.{bucket}.{base.kind}'
    choices={}
    if cost:
        choices['call' if base.kind=='fold' else 'fold']=Action('call' if base.kind=='fold' else 'fold')
    if base.kind=='call' and (not cost or role=='open'):
        _,_,lo,hi=s._legal()
        if lo is not None:
            target=max(lo,max(c)+(pot//b)*b//2)
            if target<=min(hi,16*b):
                choices['half']=Action('raise_to',target-s._street_start[p])
    return k,choices

class Session(Original):
    def __init__(self,session_id,checkpoint=None,table=None):
        if checkpoint is not None:
            if checkpoint['version']!=32:raise ValueError('Wrong version')
            checkpoint=dict(checkpoint,version=30)
        super().__init__(session_id,checkpoint)
        self.overlay=table if table is not None else json.loads((P(__file__).resolve().parents[1]/'research/dolly2-032/policy.json').read_text())
    def checkpoint(self):
        return dict(super().checkpoint(),version=32)
    def act(self,state):
        base=super().act(state)
        k,opts=alternatives(state,base)
        self.changed=self.overlay.get(k) in opts
        return opts.get(self.overlay.get(k),base)
