"""Independent size review. All targets cumulative; effective stacks only."""
from dolly_behavior056 import Context,Decision
import math

def review(c,kind,target,q,mode='balanced'):
    if not math.isfinite(q) or not 0<=q<=1:raise ValueError('equity')
    if kind=='call' and c.can_call or kind=='fold' and c.can_fold:return Decision(kind,None,'unchanged')
    if kind!='raise_to' or c.low is None or target is None or not c.low<=target<=c.high:raise ValueError('proposal')
    top=min(c.high,c.effective)
    room=top-c.current
    pot=c.pot
    opening=c.street==0 and not c.opened
    limit=4*c.bb if opening else c.current+int(pot*(1 if q<.7 else 1.5 if q<.9 else 2))
    if room>pot and q<.8:
        # Reserve meaningful chips instead of leaving a token chip behind.
        limit=min(limit,c.current+room*3//4)
    safe=min(top,limit)
    if target<=safe:return Decision(kind,target,'unchanged')
    if c.low>safe:
        if c.can_call:return Decision('call',None,'minimum too high')
        if c.can_fold:return Decision('fold',None,'minimum too high')
        raise ValueError('no legal alternative')
    fraction=.5 if q<.6 else 1 if q<.7 else .5 if q<.9 else 2/3
    if mode=='value' and q>=.8:fraction=1 if q<.9 else 1.5
    desired=5*c.bb//2 if opening else c.current+int(fraction*pot)
    return Decision('raise_to',max(c.low,min(desired,safe)),'scaled')

def unit():
    c=Context(0,0,(100,200),(4000,4000),(),200,400,4000,False,True,True)
    assert review(c,'raise_to',4000,.63).target==500
    for n in range(2,11):
        c=Context(1,0,(100,)*n,(4000,)*n,(),100,200,4000,False)
        assert review(c,'raise_to',4000,.63).target==100+c.pot
    c=Context(1,0,(100,100),(350,350),(),100,200,350,False)
    assert review(c,'raise_to',350,.63).target<350
    c=Context(1,0,(100,100),(250,250),(),100,200,250,False)
    assert review(c,'raise_to',250,.63).target==250
    c=Context(2,0,(100,200),(4000,4000),(),100,4000,4000,True,True,True)
    assert review(c,'raise_to',4000,.63).kind=='call'
    print('risk checks passed')

from collections import deque
class Mixin:
    def finish(self,net_bb):
        self.history059.append((self.forced059,self.raised059))
        super().finish(net_bb)

    def begin(self):
        super().begin()
        if not hasattr(self,'history059'):self.history059=deque(maxlen=80)
        self.forced059=self.raised059=False
        n=len(self.history059)
        jams=sum(v[0] for v in self.history059)
        frequent=n>=25 and sum(v[1] for v in self.history059)>.53*n
        self.press059=jams>=2 or (self.mode=='pressure' and frequent)
        self.raises=self.jams=self.extreme=self.vetoes=self.mediumdeep=self.mediumstrong=0
    def act(self,s):
        from learn055_sizing import Defense,choices,strength
        from train_behavior056 import context,convert
        ctx=context(s)
        self.forced059 |= ctx.cost>0 and ctx.current==ctx.effective
        self.raised059 |= ctx.cost>0 and (ctx.street>0 or ctx.current>ctx.bb)
        m=Defense.act(self,s)
        if m.kind!='raise_to':return m
        if s.street not in self.sized:
            self.sized.add(s.street)
            key,opts=choices(s,m)
            if not (s.street==3 and self.edit):
                m=opts.get(self.size_rules.get(key),m)
        if m.kind!='raise_to':return m
        c=context(s)
        target=m.amount+s._street_start[c.hero]
        q=strength(s,512)
        d=review(c,m.kind,target,q,'balanced')
        if self.press059 and q>=.8 and c.street>0:
            from dolly_behavior057 import review as value_review
            candidate=value_review(c,m.kind,target,q)
            if candidate.kind=='raise_to' and candidate.target<=c.current+3*c.pot:
                d=candidate
        self.vetoes+=int(d.target!=target)
        if d.kind=='raise_to':
            self.raises+=1
            self.jams+=int(d.target==c.high)
            self.extreme+=int(d.target-c.current>3*c.pot)
            self.mediumdeep+=int(q<.8 and d.target==c.high and d.target-c.current>c.pot)
            self.mediumstrong+=int(.60<=q<.70 and d.target-c.current>=c.pot)
            assert not self.extreme and not self.mediumdeep
        return convert(s,d)
