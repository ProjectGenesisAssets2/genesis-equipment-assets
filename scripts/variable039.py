"""Online table learning by observed, pot-normalized incremental returns."""
import copy,math
from variable038 import Table as Fixed
from dolly2_math_core import equity_features

class Table(Fixed):
    def __init__(self,n,identity,memory=None):
        if memory is not None:
            if memory['version']!=39:raise ValueError('Version')
            memory=dict(memory,version=38)
        super().__init__(n,identity,memory,False)
        self.rates=list(memory['rates']) if memory else [.08,.25]
        if len(self.rates)!=2 or any(not 0<=v<=1 for v in self.rates):raise ValueError('Memory')
    def checkpoint(self):
        return dict(super().checkpoint(),version=39,rates=self.rates.copy())
    def begin(self,seat,stacks,bb):
        super().begin(seat,stacks,bb)
        self.first=None
    def decide(self,hole,board,folded,paid,legal):
        base=a=super().decide(hole,board,folded,paid,legal)
        p=self.seat
        if self.first is None:
            self.first=[sum(i!=p and c==self.stacks[i] for i,c in enumerate(paid))/(self.n-1),len(folded)/(self.n-1)]
        live=self.n-len(folded)-1
        cost=min(max(paid),self.stacks[p])-paid[p]
        pool=sum(min(c,paid[p]+cost) for c in paid)+cost
        # Counterfactual for folding is known, even without observing opponents' hands.
        if a==1 and cost:
            q=float(equity_features(tuple(sorted(hole)),tuple(sorted(board)),live,96)[0])
            margin=q-cost/pool
            key=f'{int(bool(board))}/{int(cost>=6*self.bb)}/{int(margin>=.04)}'
            count,net=self.data.get(key,(0,0.))
            if count>=25 and margin<.04 and net/(count+16)<-.08:
                a=0
            else:self.trace.setdefault(key,(paid[p],pool))
        # Respond to frequent shoves by recovering profitable overfolds at low prices.
        if a==0 and self.rates[0]>.065 and cost and paid[p]+cost==self.stacks[p]:
            q=float(equity_features(tuple(sorted(hole)),tuple(sorted(board)),live,96)[0])
            if q>=cost/pool+.045:a=1
        # Probe a small pot when opponents have frequently folded before our first turn.
        if a==1 and 2 in legal and self.rates[1]>.18 and self.rates[0]<.04 and sum(paid)+cost<=10*self.bb:
            q=float(equity_features(tuple(sorted(hole)),tuple(sorted(board)),live,96)[0])
            if q*(live+1)>1.12 and q>cost/pool+.06:a=2
        if a!=base:self.edits+=1
        return a
    def finish(self,net):
        super().finish(net)
        if self.first is not None:
            for j,v in enumerate(self.first):self.rates[j]+=.035*(v-self.rates[j])
