"""Action-conditioned range inference. No simulator or opponent cards accepted."""
import hashlib
import math
import random
from functools import lru_cache
from statistics import mean
import eval7
from d21_stats import bucket, context, symbol, probabilities, keys
from dolly2_math_core import CARDS


def decode(events,stacks,bb):
    n=len(stacks)
    paid=[bb,bb//2] if n==2 else [bb//2,bb]+[0]*(n-2)
    live=n
    raises={}
    for p,st,slot,amount,pot,inc in events:
        assert sum(paid)==pot
        target=min(stacks[p],max(paid))
        cost=target-paid[p]
        odds=cost/(sum(min(v,target) for v in paid)+cost)
        ctx=context(st,odds,live,raises.get(st,0))
        y=symbol(slot,inc,pot,cost)
        yield p,ctx,y
        paid[p]+=amount
        if slot>=2:raises[st]=raises.get(st,0)+1
        if slot==0:live-=1


def commit_memory(a,events):
    # Hold fixed throughout a hand. Drop departed identities at table changes.
    a.frequencies={u:a.frequencies.get(u,{}) for u in a.ids if u!='D'}
    for p,ctx,y in decode(events,a.stacks,a.bb):
        if p==a.seat:continue
        u=a.ids[p]
        k=keys(ctx,0)[0]
        counts=a.frequencies[u].setdefault(k,[0]*5)
        if sum(counts)>=64:
            counts[:]=[v*.75 for v in counts]
        counts[y]+=1


def tendency(table,memory,ctx):
    key=keys(ctx,0)[0]
    prior=table.get(key,[1]*5)
    counts=memory.get(key,[0]*5)
    base=(sum(prior[2:])+1)/(sum(prior)+2)
    rate=(sum(counts[2:])+12*base)/(sum(counts)+12)
    odds=rate*(1-base)/(base*(1-rate))
    folding=(counts[0]+12*(prior[0]+1)/(sum(prior)+2))/(sum(counts)+12)
    return odds,rate,folding


class Range:
    def __init__(self,counts):
        self.counts=counts
        self.cache={}

    def likelihood(self,ctx,y,bias,group):
        key=(ctx,group)
        if key not in self.cache:
            self.cache[key]=probabilities(self.counts,ctx,group)
        q=self.cache[key]
        # A population likelihood with the player's observed aggression odds.
        return q[y]*(bias if y>=2 else 1)/(1+sum(q[2:])*(bias-1))

    def features(self,a,h,b,folded,events,draws=64,neutral=False):
        p=a.seat
        h,b=tuple(h),tuple(b)
        active=[j for j in range(a.n) if j!=p and j not in folded]
        obs=[]
        rates=[]
        for j,ctx,y in decode(events,a.stacks,a.bb):
            if j not in active:continue
            bias,rate,fold=tendency(self.counts,a.frequencies.get(a.ids[j],{}),ctx)
            assert ctx[0] in a.boards
            obs.append((j,ctx,y,bias,a.boards[ctx[0]]))
            rates.append((rate,fold))
        focus=next((z[0] for z in reversed(obs) if z[2]>=2),active[0])
        index=active.index(focus)
        remaining=[i for i in range(52) if i not in h+b]
        rng=random.Random(repr((tuple(sorted(h)),tuple(sorted(b)),len(active),'d21')))
        size=2*len(active)
        weights=total=hit=against=strong=prior=prior_hu=0.
        for _ in range(draws):
            sample=rng.sample(remaining,size+5-len(b))
            hands={j:(sample[2*t],sample[2*t+1]) for t,j in enumerate(active)}
            weight=1.
            if not neutral:
                for j,ctx,y,bias,street_board in obs:
                    weight*=self.likelihood(ctx,y,bias,bucket(hands[j],street_board))
            board=[CARDS[i] for i in (*b,*sample[size:])]
            own=eval7.evaluate(board+[CARDS[i] for i in h])
            rivals=[eval7.evaluate(board+[CARDS[x],CARDS[y]]) for x,y in hands.values()]
            best=max(rivals)
            won=float(own>=best)/(1+rivals.count(own))
            head=float(own>rivals[index])+.5*(own==rivals[index])
            weights+=weight
            total+=weight**2
            hit+=weight*won
            against+=weight*head
            strong+=weight*int(rivals[index]>own)
            prior+=won
            prior_hu+=head
        assert weights>0 and total>0
        q=hit/weights
        hu=against/weights
        ess=weights**2/total
        rate,fold=rates[-1] if rates else (0.,0.)
        return [q,hu,q-prior/draws,hu-prior_hu/draws,ess/draws,strong/weights,
                rate,fold,len(obs),sum(y>=2 for j,ctx,y,bias,board in obs if j==focus)]
