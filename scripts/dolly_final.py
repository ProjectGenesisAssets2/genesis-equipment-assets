"""Single final policy, 2-10 seats. Review the actual chip amount, not just an action label."""
from dolly076 import Dolly076
from dolly2_math_core import equity_features,exact_river_equity
import math

def risk_review(p,stacks,paid,folded,bb,street,q,proposal,targets,minimum=None):
    """targets maps legal action slots to cumulative raise totals; 0/1 map to None.
    minimum enables arbitrary legal integer raise sizing only on fullgame hosts.
    Returns (slot, cumulative target or None, reason).
    """
    assert 0<=q<=1 and math.isfinite(q) and proposal in targets
    live=[i for i in range(len(stacks)) if i!=p and i not in folded]
    assert live
    top=min(stacks[p],max(stacks[i] for i in live))
    current=min(stacks[p],max(paid))
    cost=current-paid[p]
    assert cost>=0
    pot=sum(min(x,top) for x in paid)+cost
    assert pot>0
    room=max(0,top-current)
    cap=min(top,current+int(pot*(1 if q<.70 else 1.5 if q<.90 else 2)))
    if street==0 and current<=bb:cap=min(cap,4*bb)
    # Never initiate effective all-in with an equity estimate below 80%.
    # The limit is for raises; accepting an opponent's wager is a separate decision.
    if q<.80:
        cap=min(cap,top-1)
        if room>pot:cap=min(cap,current+3*room//4)
    if proposal<2:
        if proposal==1 and cost and 0 in targets and cost*2>=stacks[p]-paid[p] and q<cost/pot+.05:
            return 0,None,'expensive-call'
        return proposal,None,'unchanged'
    t=targets[proposal]
    if t is not None and current<t<=cap:return proposal,t,'unchanged'
    # On integer-raise hosts resize instead of turning every rejected bet into a call.
    if minimum is not None and current<minimum<=cap:
        desired=current+max(1,int(pot*(.5 if q<.60 else 1 if q<.70 else .75 if q<.90 else 1.5)))
        if street==0 and current<=bb:desired=5*bb//2
        return 2,max(minimum,min(desired,cap)),'resized'
    opts=[(t,k) for k,t in targets.items() if k>=2 and t is not None and current<t<=cap]
    if opts:
        t,k=max(opts);return k,t,'smaller-legal-raise'
    if 1 in targets:
        if cost and 0 in targets and cost*2>=stacks[p]-paid[p] and q<cost/pot+.05:return 0,None,'expensive-call'
        return 1,None,'raise-veto'
    assert 0 in targets
    return 0,None,'raise-veto'

class DollyFinal(Dolly076):
    """One public policy for every seat count; no RC040 runtime switch."""
    def start(self,*args):
        super().start(*args)
        self.risk=[]
    def reviewed(self,h,b,f,c,targets,hist,minimum=None):
        proposal=super().action(h,b,f,c,list(targets),hist)
        p=self.seat;live=self.n-1-len(f)
        if proposal>=2 or (proposal==1 and min(max(c),self.stacks[p])-c[p]>0):
            q=float(exact_river_equity(tuple(h),tuple(b))) if len(b)==5 and live==1 else float(equity_features(tuple(sorted(h)),tuple(sorted(b)),live,512)[0])
        else:q=0.0
        slot,t,reason=risk_review(p,self.stacks,c,f,self.bb,len(b),q,proposal,targets,minimum)
        self.risk.append(dict(proposal=proposal,requested=targets[proposal],slot=slot,target=t,reason=reason,equity=q,paid=list(c),stacks=list(self.stacks),folded=sorted(f),street=len(b),seat=p,bb=self.bb,minimum=minimum))
        return slot,t
