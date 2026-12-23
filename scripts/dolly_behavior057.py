"""Independent experimental equity-aware risk envelope for virtual-chip Dolly."""
from dolly_behavior056 import Context,Decision
import math

def cap(c,q):
    if not math.isfinite(q) or not 0<=q<=1:raise ValueError('equity')
    if c.high is None:return None
    effective=min(c.high,c.effective)
    room=effective-c.current
    # Short effective commitment is categorically different from a deep jam.
    if room<=c.pot:return effective
    if c.street==0 and not c.opened:
        limit=min(effective,max(c.current+c.bb,4*c.bb))
        return limit-1 if q<.80 and effective==c.high and limit==effective else limit
    fraction=1.5 if q<.70 else 2 if q<.80 else 3 if q<.90 else 4
    limit=min(effective,c.current+int(fraction*c.pot))
    # Even a profitable-looking 63% vs random is not permission to risk a deep stack.
    if q<.80 and effective==c.high and limit==effective:limit-=1
    return limit

def review(c,kind,target,q,mode='adaptive'):
    if kind=='fold' and c.can_fold:return Decision(kind,None,'proposal')
    if kind=='call' and c.can_call:return Decision(kind,None,'proposal')
    if kind!='raise_to' or c.low is None or target is None or not c.low<=target<=c.high:
        raise ValueError('illegal proposal')
    hi=cap(c,q)
    if target<=hi:return Decision(kind,target,'proposal')
    if hi<c.low:
        if c.can_call:return Decision('call',None,'no_safe_raise')
        if c.can_fold:return Decision('fold',None,'no_safe_raise')
        raise ValueError('no legal alternative')
    if c.street==0 and not c.opened:desired=5*c.bb//2
    else:
        fraction=(.5 if q<.45 else .75 if q<.60 else 1 if q<.70 else 1.5 if q<.80 else 2 if q<.90 else 3)
        if mode=='strong' and .60<=q<.80:fraction=1.5
        desired=c.current+int(fraction*c.pot)
    return Decision('raise_to',max(c.low,min(hi,desired)),'equity_risk_replacement')

def unit():
    c=Context(1,0,(200,200),(10200,10200),(),100,300,10200,False)
    assert review(c,'raise_to',10200,.63).target==600
    assert review(c,'raise_to',10200,.63,'strong').target==800
    assert review(c,'raise_to',600,.63).target==600
    assert cap(c,.63)==800
    assert cap(c,.92)==1800
    assert review(c,'raise_to',10200,.92).target==1400
    c=Context(1,0,(200,200),(500,500),(),100,300,500,False)
    assert review(c,'raise_to',500,.63).target==500
    c=Context(1,0,(200,200),(800,800),(),100,300,800,False)
    assert review(c,'raise_to',800,.63).target==600
    c=Context(0,0,(50,100),(10000,10000),(),100,200,10000,False,True,True)
    assert review(c,'raise_to',4000,.63).target==250
    c=Context(1,0,(100,100,100),(10000,200,10000),(2,),100,200,10000,False)
    assert review(c,'raise_to',10000,.63).target==200
    c=Context(2,0,(500,1000),(10000,10000),(),100,10000,10000,False,True,True)
    assert review(c,'raise_to',10000,.63).kind=='call'
    assert review(c,'call',None,.63).kind=='call'
    print('12 risk regression assertions passed',flush=True)
