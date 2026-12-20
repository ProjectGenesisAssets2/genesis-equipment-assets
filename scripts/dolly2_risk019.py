"""019. Risk overlay on the frozen 017 actor, fixed before independent evaluation."""
import numpy as np
from dolly2_math_core import equity_features, exact_river_equity

def choose(state, sampled, legal):
    seat=state.current_player()
    raw=np.asarray(state.raw.information_state_tensor())
    hole=tuple(map(int,np.flatnonzero(raw[2:54])))
    board=tuple(map(int,np.flatnonzero(raw[54:106])))
    assert len(hole)==2 and len(board) in (0,3,4,5)
    street=state.street
    # Uniform reference is a strength ordering only. Selection by callers
    # was much stronger postflop in archived 011. Thresholds are hypotheses.
    q=exact_river_equity(hole,board) if street==3 else float(equity_features(hole,board,1,512)[0])
    own=state._contributions[seat]
    other=state._contributions[1-seat]
    cost=max(0,other-own)
    odds=cost/(own+other+cost)
    shove=next((a for a,v in legal.items() if v==400),None)
    if shove is not None and q>=(.665,.85,.875,.91)[street]:
        return shove
    if cost and 0 in legal:
        # Price and exposure are in chips. A free check cannot become a fold.
        floor=(.50,.54,.59,.63)[street] if cost>=8 else (.35,.40,.44,.47)[street]
        if q<max(odds,floor):return 0
    if sampled==2 and legal[2]<400 and q>=(.57,.64,.69,.74)[street]:
        return 2
    if sampled==0 and cost and q<(.49,.54,.58,.60)[street]:return 0
    assert 1 in legal
    return 1
