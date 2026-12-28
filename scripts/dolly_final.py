"""Single final policy, 2-10 seats. Review the actual chip amount, not just an action label."""
from dolly076 import Dolly076
from dolly2_math_core import equity_features,exact_river_equity
import math,json
from collections import deque
from pathlib import Path
from dolly073 import estimate
from opponent_pressure import pressure_features,pressure_veto

MODEL=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-066/policy066.json').read_text())

def calibrated_call(q,street,jam,price,raises,previous,cost_bb,ag,won):
    # Frozen 066 coefficients: one-opponent river/all-in call estimate only.
    z=math.log((q+.002)/(1.002-q))
    x=[1,z,q,int(street==5),int(street==4),int(jam),price*4,int(raises>=2),int(raises>=3),min(4,previous),math.log1p(cost_bb),ag*3,won*3,z*int(raises>=2),z*int(jam),z*price*4]
    score=sum(a*b for a,b in zip(x,MODEL['weights'],strict=True))
    return 1/(1+math.exp(-max(-40,min(40,score))))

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
    expensive=bool(cost and 0 in targets and (cost>=max(2*bb,(stacks[p]-paid[p])*.25) or street==5 and cost>=6*bb))
    bad_call=expensive and call_q<cost/call_pot+.035
    room=max(0,top-current)
    # Multiway relative strength permits value sizing without relaxing the all-in gate.
    fraction=1 if q<.70 else 1.5 if q<.90 else 2
    if len(live)>1 and street and q*(len(live)+1)>=2.2:
        fraction=max(fraction,1.5)
    cap=min(top,current+int(pot*fraction))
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

class DollyFinal(Dolly076):
    """One public policy for every seat count; no RC040 runtime switch."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.pressure_calls=deque(maxlen=120)
        self.terminal_calls=deque(maxlen=30)
    def start(self,*args):
        super().start(*args)
        self.risk=[]
        self.seen_post=False
        self.faced_post=False
        self.last_terminal_call=False
    def end(self,net_chips,history):
        if self.seen_post:self.pressure_calls.append(int(self.faced_post))
        if self.last_terminal_call:self.terminal_calls.append(float(net_chips>0)+.5*float(net_chips==0))
        super().end(net_chips,history)
    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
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
        if street:
            self.seen_post=True
            self.faced_post |= bool(cost)
        evidence=pressure_features(public_events,p,self.bb,street,c,self.stacks[p])
        extra_review=bool(cost and len(live)==1 and street in (3,4) and evidence['cost_bb']>=6 and evidence['exposure']>=.08 and (evidence['size']>=.65 or evidence['repeats']>=2))
        if cost and (cost>=max(2*self.bb,(self.stacks[p]-c[p])*.25) or street==5 and cost>=6*self.bb or extra_review):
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
        # Learned estimate calibrated on one opponent, only at terminal-call contexts.
        # Do not apply the heads-up calibration to multiway pots.
        effective=min(self.stacks[p],max(self.stacks[i] for i in live))
        terminal_call=bool(cost and (street==5 or current>=effective))
        if len(live)==1 and street and terminal_call and cost>=6*self.bb:
            nr=sum(st==street and m>=2 for _,st,m in hist)
            earlier=sum(st!=street and m>=2 for _,st,m in hist)
            ag=(sum(self.pressure_calls)+8)/(len(self.pressure_calls)+16)
            won=(sum(self.terminal_calls)+4)/(len(self.terminal_calls)+10)
            price=cost/(sum(min(x,current) for x in c)+cost)
            learned=calibrated_call(q,street,current>=effective,price,nr,earlier,cost/self.bb,ag,won)
            # Preserve learned 066 decision margin; large-call review remains conservative.
            call_q=min(call_q,learned+MODEL['margin']+.035)
        # Do not turn checks into bets simply because uniform equity is high.
        # Retain the trained core's original value decisions.
        slot,t,reason=risk_review(p,self.stacks,c,f,self.bb,street,q,proposal,targets,minimum,call_q)
        if slot==1 and 0 in targets and extra_review and not terminal_call:
            price=cost/(sum(min(x,current) for x in c)+cost)
            if pressure_veto(street,q,call_q,price,evidence,len(live)):
                slot,t,reason=0,None,'pressure-call'
        if terminal_call and len(live)==1 and street and cost>=6*self.bb:
            self.last_terminal_call=slot==1
        self.risk.append(dict(base=base,proposal=proposal,requested=targets[proposal],slot=slot,target=t,reason=reason,equity=q,call_equity=call_q,paid=list(c),stacks=list(self.stacks),folded=sorted(f),street=street,seat=p,bb=self.bb,minimum=minimum,opponent_pressure=evidence))
        return slot,t
