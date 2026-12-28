"""Public wager evidence; no opponent cards, identity-specific tuning or hidden state."""
import math

def pressure_features(events,seat,bb,street,paid,stack):
    """Event tuples: (seat, board length, slot, chips paid, pot before, raise increment).
    Raise increment is above the previous maximum contribution, not the total bet.
    """
    rivals=[e for e in events if e[0]!=seat and e[2]>=2]
    now=[e for e in rivals if e[1]==street]
    if not now:return dict(size=0.,barrels=0,repeats=0,cost_bb=0.,exposure=0.)
    e=now[-1]
    cost=max(0,min(stack,max(paid))-paid[seat])
    return dict(size=e[5]/max(bb,e[4]),barrels=len({r[1] for r in rivals if r[1]>0}),repeats=len(now),cost_bb=cost/bb,exposure=cost/max(1,stack-paid[seat]))

def pressure_veto(street,q,conditional,price,features,opponents):
    """Only additional nonterminal call review. Not a calibrated posterior.
    Keep strong hands, low-cost calls and terminal model decisions intact.
    """
    if not 0<=q<=1 or not 0<=conditional<=1 or not 0<=price<=1:raise ValueError('equity/price')
    if opponents!=1 or street not in (3,4) or q>=.75:return False
    x=features
    if x['cost_bb']<6 or x['exposure']<.08:return False
    substantial=x['size']>=.65 or x['repeats']>=2
    if not substantial:return False
    margin=.025+.025*int(x['size']>=1)+.025*int(x['barrels']>=2 or x['repeats']>=2)
    return conditional<price+margin
