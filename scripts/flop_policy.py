"""Only visible features. For a single heads-up flop decision in chip units."""
from acpc_features import cards
from dolly_policy import Policy
import math, json, functools
from pathlib import Path
import numpy as np

def node(bb,p,board,c,events):
    if p!=1 or len(board)!=3 or list(c)!=[14*bb,6*bb]:return False
    return [tuple(e[:4]) for e in events]==[
        (1,0,2,2*bb-bb//2),(0,0,2,5*bb),(1,0,1,4*bb),(0,3,2,8*bb)]

def design(h,b):
    # Equity here is a descriptor under a uniform range. The fitted targets
    # incorporate the selection of the opposing hand by its public actions.
    h,b=tuple(sorted(h)),tuple(sorted(b))
    assert len(set(h+b))==5
    hi,lo,pair,suited,gap,e,made,top,_,_,_,distinct,mx,mn,texture,flush,st,draw,hit1,hit2,ov1,ov2,block=cards(h,b)
    x=[e,e**2,e**3,hi/12,lo/12,pair,suited,gap/12,mx/12,mn/12,top/12,
       distinct<3,texture==3,texture==2,st>=3,ov1==0,ov2==0,hit1>0,hit2>0,
       made==0,made==1,made==2,made==3,made>=4,flush==3,flush==4,draw==4,block/12]
    x.extend(e*float(v) for v in x[11:28])
    return [float(v) for v in x]

@functools.lru_cache(1)
def fitted():
    return json.loads((Path(__file__).resolve().parents[1]/'research/dolly-flop/model.json').read_text())

def decide(x,origin,fit):
    preds=np.asarray(fit['heads'])@np.r_[1.,x]
    assert np.isfinite(preds).all()
    # The zero vector is the exact incremental value of folding.
    v=np.column_stack((np.zeros(len(preds)),preds))
    a=int(v.mean(axis=0).argmax())
    gain=v[:,a]-v[:,origin]
    return a if float(gain.min())>fit['margin'] else origin

class Defense(Policy):
    preserve_calls=False
    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot,mode='calibrated')
    def start(self,*args):
        super().start(*args)
        self.flop_changed=False
        self.flop_before=self.flop_choice=''
    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        base=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if not self.supervised or not node(self.bb,self.seat,b,c,public_events):return base
        self.flop_before=self.flop_choice=base[0]
        # Never replace an existing raise whose size we did not value.
        if base[0]>=2 or (self.preserve_calls and base[0]==1):return base
        choice=decide(design(h,b),base[0],fitted())
        if choice==base[0]:return base
        if choice<2 and choice not in targets:return base
        amount=28*self.bb if choice==2 else None
        if choice==2 and (minimum is None or not minimum<=amount<targets.get(3,0)):return base
        self.flop_changed=True
        self.flop_choice=choice
        self.risk[-1].update(reason='paired_defense',proposal=base,slot=choice,target=amount)
        return choice,amount
