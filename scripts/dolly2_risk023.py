"""023. Preserve 019 value shoves, cap marginal calls and avoid thin reraises."""
from dolly2_risk019 import choose
from dolly2_math_core import equity_features,exact_river_equity
from dolly2_fullgame_bridge import menu,action_for_slot
import numpy as np

def decide(s,proposal):
    legal=menu(s)
    base=choose(s,proposal,legal)
    if legal[base]==400:return base
    t=s.street
    raw=np.asarray(s.raw.information_state_tensor())
    hole=tuple(map(int,np.flatnonzero(raw[2:54])))
    board=tuple(map(int,np.flatnonzero(raw[54:106])))
    q=exact_river_equity(hole,board) if t==3 else float(equity_features(hole,board,1,512)[0])
    top=max(s._contributions)
    cost=top-s._contributions[s.current_player()]
    raises=sum(e['street']==t and e['kind']=='raise_to' for e in s.history)
    shove=next((a for a,v in legal.items() if v==400),None)
    if t and shove is not None and q>=(0,.79,.82,.86)[t] and raises<=1:
        return shove
    if cost and 0 in legal:
        if top>=60 or raises>=2:
            return 1 if q>=(.63,.74,.78,.82)[t] else 0
        if cost<=4 and q>=(.33,.40,.44,.47)[t]:return 1
        if t and cost>=10 and q<(.0,.61,.66,.69)[t]:return 0
    if base==2 and (raises or q<(.60,.72,.76,.79)[t]):return 1
    return base
