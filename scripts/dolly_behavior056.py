"""Dolly behavior supervisor, independent of the proposal policy and poker engine.
All amounts are integer chips; targets are cumulative commitments in the hand.
No opponent private cards, future cards, or terminal outcomes enter review().
Experimental prudence envelope, not a claim of equilibrium play.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Context:
    street:int
    hero:int
    paid:tuple
    stacks:tuple
    folded:tuple
    bb:int
    low:int|None
    high:int|None
    opened:bool
    can_call:bool=True
    can_fold:bool=False

    def __post_init__(self):
        n=len(self.paid)
        if not (2<=n<=10 and len(self.stacks)==n and 0<=self.hero<n and 0<=self.street<=3 and self.bb>0):
            raise ValueError('bad public state')
        if any(type(x)!=int or not 0<=x<=y for x,y in zip(self.paid,self.stacks)):
            raise ValueError('bad commitments')
        if self.hero in self.folded or not set(self.folded)<=set(range(n)):
            raise ValueError('bad folded seats')
        if (self.low is None)!=(self.high is None):
            raise ValueError('bad legal bounds')
    @property
    def current(self):return max(self.paid)
    @property
    def cost(self):return min(self.current,self.stacks[self.hero])-self.paid[self.hero]
    @property
    def pot(self):return sum(self.paid)+self.cost
    @property
    def effective(self):
        return min(self.stacks[self.hero],max((v for i,v in enumerate(self.stacks) if i!=self.hero and i not in self.folded),default=self.current))

@dataclass(frozen=True)
class Decision:
    kind:str
    target:int|None
    reason:str

FRACTIONS={'third':(1,3),'half':(1,2),'two_thirds':(2,3),'pot':(1,1),'overbet':(3,2)}

def ceiling(c):
    # An opening is not a re-raise. The envelope limits additional risk
    # relative to the pot after calling, not the displayed cumulative total.
    cap=c.current+2*c.pot
    if c.street==0 and not c.opened:
        cap=min(cap,max(c.current+c.bb,4*c.bb))
    return min(c.high,c.effective,cap)

def alternatives(c):
    out={}
    if c.can_call:out['pass']=Decision('call',None,'learned_pass')
    if c.can_fold:out['fold']=Decision('fold',None,'learned_fold')
    if c.low is None:return out
    hi=ceiling(c)
    if hi<c.low:return out
    if c.street==0 and not c.opened:
        for name,n,d in [('open2',2,1),('open25',5,2),('open3',3,1),('open4',4,1)]:
            target=n*c.bb//d
            if c.low<=target<=hi:out[name]=Decision('raise_to',target,'learned_size')
    else:
        for name,(n,d) in FRACTIONS.items():
            target=c.current+c.pot*n//d
            if c.low<=target<=hi:out[name]=Decision('raise_to',target,'learned_size')
    out['minimum']=Decision('raise_to',c.low,'legal_minimum')
    if hi==c.high:out['jam']=Decision('raise_to',hi,'effective_short_jam')
    return out

def review(c,kind,target=None,learned=None):
    if kind=='fold' and c.can_fold:return Decision(kind,None,'proposal')
    if kind=='call' and c.can_call:return Decision(kind,None,'proposal')
    if kind!='raise_to' or c.low is None or target is None or not c.low<=target<=c.high:
        raise ValueError('illegal proposal')
    if target<=ceiling(c):
        return Decision(kind,target,'proposal')
    opts=alternatives(c)
    if learned in opts:return opts[learned]
    default='open25' if c.street==0 and not c.opened else 'half'
    if default in opts:return opts[default]
    if 'minimum' in opts:return opts['minimum']
    if 'pass' in opts:return opts['pass']
    if 'fold' in opts:return opts['fold']
    raise ValueError('no safe legal alternative')
