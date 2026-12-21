"""Public-variable stack policy. Memory of observed table pressure persists between hands."""
from variable038 import Table as Fixed
from dolly2_math_core import equity_features
from pathlib import Path
import json,bisect
class Table(Fixed):
    def __init__(self,n,identity,memory=None,rules=None):
        if memory is not None:
            if memory['version']!=40:raise ValueError('Version')
            memory=dict(memory,version=38)
        super().__init__(n,identity,memory,False)
        self.pressure=memory['pressure'] if memory else .05
        if not 0<=self.pressure<=1:raise ValueError('Pressure')
        if rules is None:
            rules=json.loads((Path(__file__).resolve().parents[1]/f'research/dolly2-040/rules-{n}.json').read_text())
        self.rules=rules
    def checkpoint(self):
        return dict(super().checkpoint(),version=40,pressure=self.pressure)
    def begin(self,seat,stacks,bb):
        super().begin(seat,stacks,bb)
        self.exposure=None;self.key=None;self.applied=False
    def decide(self,hole,board,folded,paid,legal):
        base=super().decide(hole,board,folded,paid,legal)
        if self.exposure is not None:return base
        p=self.seat
        self.exposure=sum(i!=p and c==self.stacks[i] for i,c in enumerate(paid))/(self.n-1)
        live=self.n-1-len(folded)
        q=float(equity_features(tuple(sorted(hole)),tuple(sorted(board)),live,96)[0])
        cap=min(max(paid),self.stacks[p])
        call=cap-paid[p]
        price=call/(sum(min(x,cap) for x in paid)+call)
        force=any(c==self.stacks[i] and c==max(paid) for i,c in enumerate(paid))
        power=bisect.bisect_right([.8,1.25],q*(live+1))
        self.key=f'{int(self.pressure>.035)}/{int(force)}/{int(price>.20)}/{power}/{base}'
        a=self.rules.get(self.key,base)
        if a not in legal:return base
        self.edits+=int(a!=base)
        return a
    def finish(self,net):
        super().finish(net)
        if self.exposure is not None:self.pressure+=.055*(self.exposure-self.pressure)
