"""Multiway equal-stack policy. Receives public chips and only the acting player's cards."""
import json,math,bisect
from pathlib import Path
from dolly2_math_core import equity_features

class Multi:
    def __init__(self,n,rows=None):
        if type(n)!=int or not 3<=n<=10:raise ValueError('3 to 10 players required')
        self.n=n
        self.rows={} if rows is None else rows
    @classmethod
    def load(cls,n):
        data=json.loads((Path(__file__).resolve().parents[1]/f'research/dolly2-035/table-{n}.json').read_text())
        if data['players']!=n:raise ValueError('Wrong table')
        return cls(n,data['rows'])
    def export(self):
        return dict(players=self.n,rows=self.rows)
    def inputs(self,hole,board,seat,folded,paid,legal):
        n=self.n
        if len(paid)!=n or any(type(x)!=int or not 0<=x<=400 for x in paid):raise ValueError('Invalid contributions')
        if seat not in range(n) or seat in folded or not set(folded)<=set(range(n)) or paid[seat]==400:raise ValueError('Invalid seat')
        live=n-1-len(set(folded))
        if live<1 or 1 not in legal or not set(legal)<=set(range(4)):raise ValueError('Invalid menu')
        cost=max(paid)-paid[seat]
        pot=sum(paid)
        if not pot or ((0 in legal)!=bool(cost)):raise ValueError('Price disagrees with menu')
        q=float(equity_features(tuple(sorted(hole)),tuple(sorted(board)),live,96)[0])
        odds=cost/(pot+cost)
        relative=q*(live+1)
        bucket=bisect.bisect_right([.55,.85,1.1,1.45,2.0],relative)
        margin=bisect.bisect_right([-.12,-.03,.03,.12],q-odds)
        street=0 if not board else 2 if len(board)==5 else 1
        price=0 if not cost else 3 if max(paid)==400 else 1 if odds<.20 else 2
        key=f'{street}/{price}/{bucket}/{margin if cost else 0}'
        fallback=0 if cost and q<odds else 1
        if 2 in legal and relative>1.7 and q>odds+.1:fallback=2
        return key,fallback,pot+cost,paid[seat]
    def decide(self,hole,board,seat,folded,paid,legal):
        key,fallback,_,_=self.inputs(hole,board,seat,folded,paid,legal)
        for action in self.rows.get(key,[]):
            if action in legal:return action
        return fallback
