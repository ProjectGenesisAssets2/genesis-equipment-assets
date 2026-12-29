"""Experimental public-information contextual controller for virtual-chip research.
Range and continuation probabilities are hypotheses, not calibrated posteriors.
"""
from collections import Counter,deque,defaultdict
import math,random
import eval7
from dolly2_math_core import CARDS
from dolly_final import DollyFinal,risk_review

WINDOWS=[set(range(i,i+5)) for i in range(9)]+[{12,0,1,2,3}]
def rank(h,b):
    return eval7.evaluate([CARDS[c] for c in tuple(h)+tuple(b)])
def straight_count(cards):
    ranks={c//4 for c in cards}
    return max(len(ranks&w) for w in WINDOWS)
def texture(h,b,previous=()):
    own=rank(h,b)>>24
    suits=Counter(c%4 for c in b)
    flush=max(suits.values())>=3
    straight=straight_count(b)>=3
    paired=len({c//4 for c in b})<len(b)
    low_pair=own==1 and not any(c//4>=max(x//4 for x in b) for c in h if sum(y//4==c//4 for y in tuple(h)+tuple(b))>=2)
    danger=(flush and own<5) or (straight and own<4) or (paired and own<6)
    new_flush=bool(previous and flush and max(Counter(c%4 for c in previous).values())<3)
    new_straight=bool(previous and straight and straight_count(previous)<3)
    return dict(category=own,low_pair=low_pair,flush=flush,straight=straight,paired=paired,danger=danger,new_threat=new_flush or new_straight)

def draw_quality(pair,board):
    if len(board)>=5:return 0.
    cards=pair+board
    suits=Counter(c%4 for c in cards)
    flush=any(v==4 and any(c%4==s for c in pair) for s,v in suits.items())
    straight=straight_count(cards)==4 and straight_count(board)<4
    return .8*int(flush)+.45*int(straight)

def likelihood(pair,boards,events,seat):
    # Aggression is compatible with strong made hands, draws or bluffs.
    # A nonzero floor preserves bluff mass; no hidden opponent data.
    w=1.
    for p,st,move,paid,pot,inc in events:
        if p!=seat or move<2 or st not in boards or st==0:continue
        b=boards[st]
        category=rank(pair,b)>>24
        evidence=min(2.5,.40*category+draw_quality(pair,b))
        size=min(1.5,inc/max(1,pot))
        w*=.65+(.55+.35*size)*evidence
    return max(.15,min(8.,w))

def range_estimate(h,b,live,boards,events,draws=128):
    h,b=tuple(h),tuple(b)
    deck=[c for c in range(52) if c not in h+b]
    rng=random.Random(repr((tuple(sorted(h)),tuple(sorted(b)),tuple(live),tuple(sorted(boards.items())),tuple(events),draws)))
    share=continued=0.
    for _ in range(draws):
        d=rng.sample(deck,4*len(live)+5-len(b))
        runout=b+tuple(d[4*len(live):])
        own=rank(h,runout);ranks=[];cont=[]
        for j,p in enumerate(live):
            a=tuple(d[4*j:4*j+2]);c=tuple(d[4*j+2:4*j+4])
            x,y=likelihood(a,boards,events,p),likelihood(c,boards,events,p)
            selected=a if rng.random()<x/(x+y) else c
            other=c if selected==a else a
            # Continuing against a raise biases toward stronger hands / live draws.
            # Mix rather than discard the weaker hand; this is an explicit proxy.
            qa=(rank(selected,b)>>24)+draw_quality(selected,b)
            qb=(rank(other,b)>>24)+draw_quality(other,b)
            stronger=other if (qb,rank(other,b))>(qa,rank(selected,b)) else selected
            ranks.append(rank(selected,runout))
            cont.append(rank(stronger if rng.random()<.65 else selected,runout))
        if all(own>=v for v in ranks):share+=1/(1+sum(own==v for v in ranks))
        if all(own>=v for v in cont):continued+=1/(1+sum(own==v for v in cont))
    return share/draws,continued/draws

def fold_lower(rows):
    n=len(rows)
    if n<12:return 0.
    p=(sum(rows)+1)/(n+4)
    return max(0.,p-1.28*math.sqrt(p*(1-p)/(n+4)))

def raise_proxy(pot,cost,extra,qcall,qcontinue,f):
    # Incremental chips relative to folding; assumes a single caller, no further
    # raises or future betting. For flop/turn this is NOT a true action EV.
    assert pot>0 and cost>=0 and extra>0 and all(0<=x<=1 for x in (qcall,qcontinue,f))
    call=qcall*(pot+cost)-cost
    raise_ev=f*pot+(1-f)*(qcontinue*(pot+cost+2*extra)-cost-extra)
    return raise_ev-call

def size_bucket(extra,pot):
    return int(extra/max(1,pot)>=.5)

class ContextFinal(DollyFinal):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fold_responses=defaultdict(lambda:deque(maxlen=80))
    def start(self,*args):
        super().start(*args)
        self.boards={}
        self.fold_responses=defaultdict(lambda:deque(maxlen=80),{k:v for k,v in self.fold_responses.items() if k[0] in self.ids})
    def observe_board(self,b):
        if b:self.boards.setdefault(len(b),tuple(b))
    def observe_public(self,events):
        # One first response per opponent to our latest unsuperseded raise.
        pending=None;seen=set()
        for p,st,m,paid,pot,inc in events:
            if pending and st!=pending[0]:pending=None
            if p==self.seat:
                pending=(st,size_bucket(inc,pot)) if m>=2 else None
                seen=set()
                continue
            if pending and p not in seen:
                self.fold_responses[(self.ids[p],pending[1])].append(int(m==0))
                seen.add(p)
            if m>=2:pending=None
    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        self.observe_board(b)
        slot,t=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        p=self.seat;st=len(b)
        if not st or minimum is None or not any(k>=2 for k in targets):return slot,t
        live=[i for i in range(self.n) if i!=p and i not in f]
        effective=min(self.stacks[p],max(self.stacks[i] for i in live))
        current=min(max(c),self.stacks[p]);cost=current-c[p]
        pot=sum(min(v,effective) for v in c)
        if not pot or effective<=current:return slot,t
        prior=self.boards.get(4 if st==5 else 3 if st==4 else 0,())
        tx=texture(tuple(h),tuple(b),prior)
        # Only review consequential raises and occasional modest pressure candidates.
        large=slot>=2 and t is not None and (t-c[p]>=max(6*self.bb,.12*self.stacks[p]) or t>=.55*self.stacks[p])
        one=len(live)==1 and c[live[0]]<self.stacks[live[0]]
        possible_bluff=slot==1 and one and st in (3,4) and tx['category']<=1 and c[p]<.25*self.stacks[p]
        if not (large or possible_bluff):return slot,t
        q=float(self.risk[-1]['equity'])
        qr,qc=range_estimate(tuple(h),tuple(b),live,self.boards,public_events)
        qr=min(q,qr)
        bets=[e for e in public_events if e[0] in live and e[2]>=2 and e[1]>0]
        barrels=max((len({e[1] for e in bets if e[0]==i}) for i in live),default=0)
        pressure=bool(barrels>=2 or sum(e[1]==st for e in bets)>=2)
        rf=0.;delta=None
        if large:
            # Weak made hands or newly completed threats require stronger evidence
            # before committing a large part of the stack. Preserve strong relative
            # multiway value unless there is clear range/texture conflict.
            substantial=t>=.55*self.stacks[p] or t-current>=.75*(pot+cost)
            vulnerable=(tx['low_pair'] or tx['category']<=3 and tx['danger'] and (pressure or tx['new_threat']))
            relative=qr*(len(live)+1)
            weak_value=qc<(.56 if one else 1.25/(len(live)+1))
            if one:
                rf=fold_lower(self.fold_responses[(self.ids[live[0]],size_bucket(t-current,pot))])
                delta=raise_proxy(pot,cost,t-current,qr,qc,rf)
            veto=substantial and vulnerable and (weak_value or pressure and (delta is None or delta<.12*pot))
            veto|=substantial and t>=.75*self.stacks[p] and relative<1.35 and weak_value
            if veto:
                cap=min(effective-1,current+int((pot+cost)*(.25 if tx['low_pair'] else .45)),int(.55*self.stacks[p]))
                if not cost and minimum<=cap:
                    slot,t=2,cap
                    why='texture-resize'
                else:
                    slot,t=1,None
                    if cost and 0 in targets and qr<cost/(pot+cost)+.035:slot=0
                    why='texture-veto'
                self.risk[-1].update(slot=slot,target=t,reason=why)
        elif possible_bluff:
            # Experimental pressure only with observed response history and a
            # conservative positive proxy; no automatic all-ins or huge bluffs.
            extra=min(int(.5*(pot+cost)),int(.25*self.stacks[p])-cost)
            target=current+extra
            if extra>=self.bb and minimum<=target<effective:
                rf=fold_lower(self.fold_responses[(self.ids[live[0]],size_bucket(extra,pot))])
                delta=raise_proxy(pot,cost,extra,qr,qc,rf)
                if rf>=.48 and delta>.15*pot and qr<.50:
                    probe=dict(targets);probe[2]=target
                    m,to,why=risk_review(p,self.stacks,c,f,self.bb,st,qr,2,probe,minimum,qr)
                    if m>=2 and to==target:
                        slot,t=2,target
                        self.risk[-1].update(slot=slot,target=t,reason='observed-pressure')
        self.risk[-1].update(context=dict(texture=tx,range_equity=qr,continuing_equity=qc,fold_lower=rf,raise_proxy_delta=delta,barrels=barrels))
        return slot,t
