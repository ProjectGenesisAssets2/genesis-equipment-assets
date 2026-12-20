"""Dolly 022. Heads-up, 200 BB, 400 chips. Public information only."""
import numpy as np
from dolly2_math_core import exact_river_equity,equity_features

def decide(s,proposal):
    raw=np.asarray(s.raw.information_state_tensor())
    hole=tuple(map(int,np.flatnonzero(raw[2:54])))
    board=tuple(map(int,np.flatnonzero(raw[54:106])))
    t=s.street
    q=exact_river_equity(hole,board) if t==3 else float(equity_features(hole,board,1,512)[0])
    seat=s.current_player()
    paid=s._contributions[seat]
    top=max(s._contributions)
    cost=top-paid
    odds=cost/(2*top)
    raises=sum(e['street']==t and e['kind']=='raise_to' for e in s.history)
    menu=s.action_menu()
    if cost:
        floor=(.34,.37,.41,.46)[t] if cost<=4 else (.47,.50,.53,.56)[t]
        if raises>=2:floor+=.075
        if top>=80:floor=max(floor,(.61,.65,.69,.72)[t])
        if top==400:floor=max(floor,(.70,.73,.77,.80)[t])
        if q<max(odds,floor):return 0
    if menu[4] and q>=(.785,.93,.945,.96)[t]:return 4
    if menu[3] and q>=(.615,.755,.79,.835)[t] and raises<2:return 3
    if menu[2] and raises==0:
        if q>=(.46,.55,.59,.64)[t] or (proposal==2 and q>.42):return 2
    return 1
