"""Public-information poker arithmetic for the academic Dolly simulator.

Uniform unknown-hand sampling is an explicit reference model, NOT an estimate
of a particular opponent's posterior range after betting. No hidden state is
accepted. All-in call EV is valid only if no further betting is possible.
"""
import hashlib
import itertools
import random
from functools import lru_cache

import eval7
import numpy as np

RANKS = '23456789TJQKA'
SUITS = 'cdhs'
# OpenSpiel information tensor order is rank-major, then suit.
CARD_NAMES = tuple(r+s for r in RANKS for s in SUITS)
CARDS = tuple(eval7.Card(s) for s in CARD_NAMES)


def validate_cards(hole, board):
    hole, board = tuple(sorted(hole)), tuple(sorted(board))
    if len(hole)!=2 or len(board) not in (0,3,4,5):
        raise ValueError('Expected two private cards and 0/3/4/5 public cards')
    if any(type(i) not in (int, np.int64, np.int32) or not 0<=i<52 for i in hole+board):
        raise ValueError('Invalid rank-major card index')
    if len(set(hole+board)) != len(hole+board): raise ValueError('Duplicate card')
    return hole, board


@lru_cache(maxsize=150000)
def equity_features(hole, board, opponents, samples=64):
    hole, board = validate_cards(hole, board)
    if not 1 <= opponents <= 9: raise ValueError('One through nine opponents required')
    if samples < 2: raise ValueError('At least two samples required')
    known=set(hole+board); deck=[i for i in range(52) if i not in known]
    sd=int.from_bytes(hashlib.sha256(repr((hole,board,opponents,samples)).encode()).digest()[:8],'big')
    rng=random.Random(sd)
    shares=[]
    for _ in range(samples):
        draw=rng.sample(deck,5-len(board)+2*opponents)
        runout=board+tuple(draw[:5-len(board)])
        bc=[CARDS[c] for c in runout]
        hero=eval7.evaluate([CARDS[c] for c in hole]+bc)
        ranks=[hero]+[eval7.evaluate([CARDS[c] for c in draw[5-len(board)+2*j:5-len(board)+2*j+2]]+bc) for j in range(opponents)]
        best=max(ranks)
        shares.append(1/ranks.count(best) if hero==best else 0.)
    hr=sorted([c//4 for c in hole],reverse=True)
    category=(eval7.evaluate([CARDS[c] for c in hole+board])>>24)/8 if board else 0.
    ranks=[c//4 for c in board]; suits=[c%4 for c in board]
    return np.array([np.mean(shares),np.std(shares)/np.sqrt(samples),category,
                     hr[0]/12,hr[1]/12,float(hr[0]==hr[1]),float(hole[0]%4==hole[1]%4),
                     (hr[0]-hr[1])/12,len(board)/5,opponents/9,
                     (len(ranks)-len(set(ranks)))/3,
                     max([suits.count(s) for s in range(4)],default=0)/5],np.float32)


def tensor_features(tensor, players, samples=64):
    x=np.asarray(tensor,dtype=np.float32)
    base=players+104
    if (len(x)-base)%3: raise ValueError('Unexpected OpenSpiel tensor layout')
    hole=tuple(map(int,np.flatnonzero(x[players:players+52])))
    board=tuple(map(int,np.flatnonzero(x[players+52:base])))
    out=x.copy(); offset=base+2*((len(x)-base)//3)
    out[offset:]/=400.
    # Constant table size is only a reference feature, not count of live players.
    extra=equity_features(hole,board,players-1,samples) if len(hole)==2 else np.zeros(12,np.float32)
    return np.r_[out,extra].astype(np.float32)


def exact_river_equity(hole, board):
    hole,board=validate_cards(hole,board)
    if len(board)!=5: raise ValueError('Exact enumerator requires a complete board')
    deck=[i for i in range(52) if i not in set(hole+board)]
    bc=[CARDS[c] for c in board]
    rank=eval7.evaluate([CARDS[c] for c in hole]+bc)
    total=0.;count=0
    for pair in itertools.combinations(deck,2):
        other=eval7.evaluate([CARDS[c] for c in pair]+bc)
        total += float(rank>other)+.5*float(rank==other); count+=1
    assert count==990
    return total/count


def showdown_payouts(contributions, folded, ranks):
    """Layered pots including dead money and unmatched-bet refunds.

    Exact float shares are used internally. Integer odd-chip allocation belongs
    to the simulator's seat-order rule and is intentionally not invented here.
    """
    c=np.asarray(contributions,dtype=float)
    if c.ndim!=1 or len(c)!=len(folded) or len(c)!=len(ranks) or len(c)<2:
        raise ValueError('Mismatched player arrays')
    if not np.isfinite(c).all() or np.any(c<0):raise ValueError('Invalid contributions')
    out=np.zeros(len(c));last=0.
    for level in sorted(set(c)-{0.}):
        owners=np.flatnonzero(c>=level)
        amount=(level-last)*len(owners);last=level
        if len(owners)==1:
            out[owners[0]]+=amount # Unmatched excess is returned, even if folded.
            continue
        eligible=[i for i in owners if not folded[i]]
        if not eligible: raise ValueError('Pot layer has no eligible contender')
        best=max(ranks[i] for i in eligible)
        winners=[i for i in eligible if ranks[i]==best]
        out[winners]+=amount/len(winners)
    if not np.isclose(out.sum(),c.sum(),atol=1e-8,rtol=0):raise AssertionError('Chip conservation failed')
    return out


def allin_call_delta(hole, board, hero, contributions, folded, call, samples=1024):
    """EV(call)-EV(fold), under a uniform conditional unknown-card model.

    Caller must guarantee: every nonfolded opponent has completed betting;
    `call` is the remaining legal cost, capped by hero's stack. Contributions
    are before the call. Future betting/fold equity is not modeled.
    """
    hole,board=validate_cards(hole,board)
    n=len(contributions)
    if not 2<=n<=10 or len(folded)!=n or not 0<=hero<n or folded[hero]:
        raise ValueError('Invalid table/hero')
    c=np.asarray(contributions,dtype=float)
    if not np.isfinite(c).all() or np.any(c<0) or not np.isfinite(call) or call<0:
        raise ValueError('Invalid chips')
    if call>max(c)-c[hero]+1e-8:raise ValueError('Call exceeds amount owed')
    if samples<2:raise ValueError('At least two samples required')
    live=[i for i in range(n) if not folded[i] and i!=hero]
    if not live:raise ValueError('No opponent remains')
    after=c.copy();after[hero]+=call
    fold_mask=list(folded);fold_mask[hero]=True
    # Refunds are rank independent. Other pots have eligible live opponents.
    fold_refund=showdown_payouts(c,fold_mask,np.zeros(n))[hero]
    deck=[i for i in range(52) if i not in set(hole+board)]
    sd=int.from_bytes(hashlib.sha256(repr((hole,board,hero,tuple(c),tuple(folded),call,samples)).encode()).digest()[:8],'big')
    rng=random.Random(sd);deltas=[]
    for _ in range(samples):
        draw=rng.sample(deck,5-len(board)+2*len(live))
        bc=[CARDS[c] for c in board+tuple(draw[:5-len(board)])]
        ranks=np.zeros(n,dtype=np.int64)
        ranks[hero]=eval7.evaluate([CARDS[c] for c in hole]+bc)
        for j,p in enumerate(live):
            ranks[p]=eval7.evaluate([CARDS[c] for c in draw[5-len(board)+2*j:5-len(board)+2*j+2]]+bc)
        deltas.append(showdown_payouts(after,folded,ranks)[hero]-call-fold_refund)
    a=np.asarray(deltas)
    return dict(mean=float(a.mean()),standard_error=float(a.std(ddof=1)/np.sqrt(samples)),
                samples=samples,range_model='uniform unknown cards; not a betting-conditioned posterior',
                future_betting=False)
