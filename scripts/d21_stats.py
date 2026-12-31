"""Public betting contexts and empirical action likelihoods for Dolly 2.1."""
from collections import Counter
from functools import lru_cache
from math import log, exp
import eval7
from dolly2_math_core import CARDS, equity_features


@lru_cache(maxsize=169)
def pre(a,b,suited):
    assert a>b or not suited
    return min(9,int(10*float(equity_features((4*a,4*b+int(not suited)),(),1,384)[0])))


def bucket(h,board):
    a,b=sorted([h[0]//4,h[1]//4],reverse=True)
    if not board:
        return pre(a,b,h[0]%4==h[1]%4)
    ranks=[i//4 for i in board]
    cat=eval7.evaluate([CARDS[i] for i in (*h,*board)])>>24
    public_pair=len(set(ranks))<len(ranks)
    if cat<=1:
        hit=max((x for x in (a,b) if x in ranks or a==b),default=-1)
        made=(3 if hit>=max(ranks) else 2 if hit>=0 else int(a>=10))
        if len(board)<5:
            suits=[i%4 for i in (*h,*board)]
            if any(suits.count(s)==4 and s in suits[:2] for s in range(4)):
                made+=4
        return made
    return 8+2*(cat-2)+int(public_pair)


def context(st,odds,live,raises):
    price=0 if not odds else 1 if odds<=.26 else 2 if odds<=.38 else 3
    return st,price,int(live>2),int(raises>0)


def symbol(slot,inc,pot,price):
    if slot<2:
        return slot
    ratio=inc/max(1,pot+price)
    return 2 if ratio<=.61 else 3 if ratio<=1.2 else 4


def keys(ctx,b):
    s,p,m,r=ctx
    return [f'{s}/{int(p>0)}',f'{s}/{int(p>0)}/{b}',f'{s}/{p}/{b}/{m}/{r}']


def record(counts,ctx,b,y):
    for k in keys(ctx,b):
        counts.setdefault(k,[0]*5)[y]+=1


def probabilities(counts,ctx,b):
    # Hierarchical Dirichlet shrinkage from pooled to hand-specific contexts.
    q=[.2]*5
    for k,prior in zip(keys(ctx,b),(5,20,32)):
        ns=counts.get(k)
        if ns:
            den=sum(ns)+prior
            q=[(n+prior*p)/den for n,p in zip(ns,q)]
    return q
