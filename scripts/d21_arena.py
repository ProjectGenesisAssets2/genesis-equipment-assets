"""Adversarial distribution for training only. Every opponent uses its own information."""
import math
import random
from dolly2_math_core import equity_features
from d21_stats import bucket, context, symbol, record


def logistic(z):
    return 1/(1+math.exp(-max(-35,min(35,z))))


def genome(r):
    return [r.random() for _ in range(8)]


def mutate(parents,r):
    return [min(1.,max(0.,r.choice(parents)[j]+r.gauss(0,.15))) for j in range(8)]


class Opponent:
    def __init__(self,genes,stats=None,namespace='search'):
        self.genes=genes
        self.stats=stats
        self.namespace=namespace

    def __call__(self,i,uid,count,p,h,b,c,f,stacks,events,menu,minimum):
        tight,bluff,frequency,barrel,defend,scale,trap,polar=self.genes
        rng=random.Random(f'{self.namespace}/{i}/{uid}/{count}')
        attack,defense,size=rng.random(),rng.random(),rng.random()
        live=len(c)-len(f)
        value=float(equity_features(tuple(h),tuple(b),live-1,64)[0])
        strength=1-(1-value)**(live-1)
        price=min(stacks[p],max(c))-c[p]
        pot=sum(c)
        pool=sum(min(t,min(stacks[p],max(c))) for t in c)+price
        odds=price/pool
        raises=sum(e[1]==len(b) and e[2]>=2 for e in events)
        previous=any(e[0]==p and e[1]<len(b) and e[2]>=2 for e in events)
        initiative=barrel if previous else frequency
        cutoff=(.33 if not b else .52)+.24*tight+.075*min(raises,2)
        v=logistic(18*(strength-cutoff))
        mix=(1-v)*bluff*(1-strength)**(1+2*polar)
        probe=(.18+.79*initiative)*(v*(1-.4*trap)+mix)/(1+.55*raises)
        target=None
        if minimum is not None and attack<probe:
            fraction=(.30+.95*scale+.40*(size-.5)) if b else (.5 if scale<.25 else 1 if scale<.8 else 1.5)
            target=min(menu[3],max(minimum,max(c)+round((pot+price)*fraction)))
            slot=3 if target==menu[3] else 2
        elif price>0 and 0 in menu:
            # A wide defense against large bluffs can be selected by the search.
            cut=odds+.16*(tight-.5)+(.26-.34*defend)*min(1,price/max(1,pot-price))
            slot=int(defense<logistic(18*(value-cut)))
        else:
            slot=1
        if self.stats is not None:
            inc=target-max(c) if target is not None else 0
            record(self.stats,context(len(b),odds,live,raises),bucket(h,b),
                   symbol(slot,inc,pot,price))
        return slot,target
