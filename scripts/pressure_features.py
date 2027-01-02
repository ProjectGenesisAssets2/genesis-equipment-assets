"""Session memory from completed public actions, shared by fit and inference."""
from math import log

def observation(seat,events):
    # Opponent open, postflop bet frequency, flop re-raises, later folds,
    # postflop bet after hero checks. Include all responses, not only edits.
    z=[0]*10
    def add(k,v):
        z[2*k]+=int(v)
        z[2*k+1]+=1
    for i,(p,st,m) in enumerate(events):
        if p==seat:continue
        if i==0:add(0,m>=2)
        if not st:continue
        new=i==0 or events[i-1][1]!=st
        facing=not new and events[i-1][2]>=2
        if not facing:
            add(1,m>=2)
            if not new:add(4,m>=2)
        else:add(2 if st==3 else 3,m>=2 if st==3 else m==0)
    return z

def features(history,street,kind,pot,need,e,seat):
    assert street in (4,5) and kind in ('check','lead','face')
    t=[sum(a) for a in zip(*history)] if history else [0]*10
    rates=[(t[i]+1)/(t[i+1]+2)-.5 for i in range(0,10,2)]
    x=[1.,float(street==5),float(kind=='lead'),float(kind=='face'),float(seat),
       log(pot/6),need/pot,e-.5,(e-.5)**2]
    return x+rates+[z*v for z in rates for v in x[1:5]]+[z*(e-.5) for z in x[1:5]]

def context(street,events,need):
    count=sum(x[1]==street for x in events)
    if count>=2:return None
    return 'face' if need else 'check' if count else 'lead'
