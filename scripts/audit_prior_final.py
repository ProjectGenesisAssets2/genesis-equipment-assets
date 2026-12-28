"""Single final policy, 2-10 seats. Review the actual chip amount, not just an action label."""
from dolly076 import Dolly076
from dolly2_math_core import equity_features,exact_river_equity
import math
from dolly073 import estimate, pots

def risk_review(p,stacks,paid,folded,bb,street,q,proposal,targets,minimum=None,call_q=None):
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
    call_pot=sum(min(x,current) for x in paid)+cost
    call_q=q if call_q is None else call_q
    assert 0<=call_q<=1
    # Large calls must pay for the actual contestable pot, not side pots above our call.
    expensive=bool(cost and 0 in targets and cost>=max(2*bb,(stacks[p]-paid[p])*.25))
    bad_call=expensive and call_q<cost/call_pot+.035
    room=max(0,top-current)
    cap=min(top,current+int(pot*(1 if q<.70 else 1.5 if q<.90 else 2)))
    if street==0 and current<=bb:cap=min(cap,4*bb)
    # Never initiate effective all-in with an equity estimate below 80%.
    # The limit is for raises; accepting an opponent's wager is a separate decision.
    if q<.80:
        cap=min(cap,top-1)
        if room>pot:cap=min(cap,current+3*room//4)
    if proposal<2:
        if proposal==1 and bad_call:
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
        if bad_call:return 0,None,'expensive-call'
        return 1,None,'raise-veto'
    assert 0 in targets
    return 0,None,'raise-veto'

class PriorFinal(Dolly076):
    """One public policy for every seat count; no RC040 runtime switch."""
    def start(self,*args):
        super().start(*args)
        self.risk=[]
        self.value_streets=set()
    def reviewed(self,h,b,f,c,targets,hist,minimum=None):
        base=super().action(h,b,f,c,list(targets),hist)
        proposal=base
        p=self.seat
        live=[i for i in range(self.n) if i!=p and i not in f]
        street=len(b)
        current=min(max(c),self.stacks[p])
        cost=current-c[p]
        q=float(exact_river_equity(tuple(h),tuple(b))) if street==5 and len(live)==1 else float(equity_features(tuple(sorted(h)),tuple(sorted(b)),len(live),512)[0])
        # Range-aware call estimate: only completed public history and present bets.
        # Use layer-specific expected payout so side pots cannot distort the price.
        call_q=q
        if cost>=max(2*self.bb,(self.stacks[p]-c[p])*.25):
            profiles={}
            for i in live:
                bets=sum(uid==self.ids[i] and st==street and m>=2 for uid,st,m in hist)
                memory=self.memo.get(self.ids[i],())
                agg=(2+sum(x[1] for x in memory))/(8+len(memory))
                profiles[i]=min(.75,.35+.25*(1-agg)) if bets else .10
            # Restrict each layer to already committed money for the call review.
            # Projected future payments are excluded.
            actual=[]
            prev=0
            after=list(c);after[p]+=cost
            for level in sorted({min(x,current) for x in after if x}):
                owners=[i for i,v in enumerate(after) if v>=level]
                actual.append(((level-prev)*len(owners),0,[i for i in owners if i!=p and i not in f]))
                prev=level
            if actual:
                _,shares=estimate(tuple(h),tuple(b),profiles,actual,256)
                call_q=sum(x[0]*s for x,s in zip(actual,shares))/sum(x[0] for x in actual)
        # Value intervention at most once per street, only when no raise has been
        # made on this street. Same thresholds for every table size.
        value=False
        if base==1 and street not in self.value_streets and 2 in targets and not any(st==street and m>=2 for _,st,m in hist):
            threshold=max(.40,1.30/(len(live)+1)) if street else max(.48,1.35/(len(live)+1))
            if q>=threshold and (not cost or street==0 and current<=self.bb):
                proposal=2
                value=True
                self.value_streets.add(street)
        slot,t,reason=risk_review(p,self.stacks,c,f,self.bb,street,q,proposal,targets,minimum,call_q)
        if value and slot>=2 and minimum is not None:
            # Prefer a legal value size rather than the full pot when opening.
            desired=(5*self.bb//2 if not street else current+max(1,(sum(c)+cost)*2//3))
            if t is not None and minimum<=desired<t:t=desired
        if value and slot>=2:reason='value-bet'
        self.risk.append(dict(base=base,proposal=proposal,requested=targets[proposal],slot=slot,target=t,reason=reason,equity=q,call_equity=call_q,paid=list(c),stacks=list(self.stacks),folded=sorted(f),street=street,seat=p,bb=self.bb,minimum=minimum))
        return slot,t
