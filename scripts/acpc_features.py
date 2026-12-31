"""200 BB two-seat imitation features, in big blinds; no hidden opponent data."""
from functools import lru_cache
from collections import Counter
import math,random
import eval7
CARDS=[eval7.Card(r+s) for r in '23456789TJQKA' for s in 'cdhs']
INDEX={str(c):i for i,c in enumerate(CARDS)}
SIZES=(1/3,.5,.75,1.,1.5)

def tokens(raw):
    return tuple(INDEX[raw[i:i+2]] for i in range(0,len(raw),2))

@lru_cache(6000)
def cards(h,b):
    # Canonical rank/suit feature order. Common random numbers are for
    # estimating showdown share only, independent of the hidden deck.
    known=h+b
    rest=[CARDS[c] for c in range(52) if c not in known]
    hero=[CARDS[c] for c in h]
    board=[CARDS[c] for c in b]
    hi,lo=sorted((c//4 for c in h),reverse=True)
    ranks=[c//4 for c in b]
    suits=Counter(c%4 for c in b)
    made=eval7.evaluate(hero+board) if b else 0
    br=eval7.evaluate(board) if len(board)==5 else 0
    def straight(r):
        r=set(r)
        if 12 in r:r.add(-1)
        return max(len(r.intersection(range(i,i+5))) for i in range(-1,9))
    common=max([suits[s]+sum(x%4==s for x in h) for s in range(4)])
    rng=random.Random(bytes(known))
    n=64 if b else 600
    points=0
    for _ in range(n):
        sample=rng.sample(rest,7-len(b))
        shown=board+sample[2:]
        u=made if len(b)==5 else eval7.evaluate(hero+shown)
        v=eval7.evaluate(shown+sample[:2])
        points+=(u>v)+.5*(u==v)
    return (hi,lo,hi==lo,h[0]%4==h[1]%4,hi-lo,points/n,
            made>>24,(made>>16)&15,(made>>12)&15,(made>>8)&15,br>>24,
            len(set(ranks)),max(ranks,default=-1),min(ranks,default=-1),
            max(suits.values(),default=0),common,straight(ranks),straight(ranks+[hi,lo]),
            ranks.count(hi),ranks.count(lo),sum(v>hi for v in ranks),sum(v>lo for v in ranks),
            max([c//4 for c in h if suits[c%4]>=2],default=-1))

def features(h,b,p,c,events):
    """Inputs are hero cards, visible board, seat, contributions and public actions only."""
    high=max(c)
    need=high-c[p]
    st=len(b)
    aggs=[e for e in events if e[2]>=2]
    street=[e for e in events if e[1]==st]
    before=[e for e in aggs if e[1]<st]
    return (st,p,len(street),sum(e[2]>=2 for e in street),len(aggs),
            sum(e[0]==p for e in aggs),int(bool(before) and before[-1][0]==p),
            bool(need),need,high,c[p],need/(2*high),(200-high)/(2*high),
            aggs[-1][3] if aggs else 0,aggs[0][3] if aggs else 0,
            int(bool(events) and events[0][2]==1),int(high>=200),
            *cards(tuple(sorted(h)),tuple(sorted(b))))

def category(k,price):
    return k if k<=1 else 7 if k==3 else 2+min(range(len(SIZES)),key=lambda i:abs(SIZES[i]-price))
