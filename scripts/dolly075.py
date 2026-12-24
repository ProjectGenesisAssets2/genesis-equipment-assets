"""075: test price-aware veto of 074's two fold rules. Same preflop, same snapshot."""
from dolly074 import Dolly074

class Dolly075(Dolly074):
    def start(self,ids,stacks,bb):
        super().start(ids,stacks,bb)
        self.veto=None

    def action(self,hole,board,folded,paid,legal,history):
        before=self.change
        move=super().action(hole,board,folded,paid,legal,history)
        if before or not self.change or move!=0:return move
        assert self.change[1].split('.')[2]=='1' and 1 in legal
        seat=self.seat
        target=min(max(paid),self.stacks[seat])
        cost=target-paid[seat]
        available=sum(min(v,target) for v in paid)+cost
        assert 0<cost<=available
        # Cap contributions at hero's stack. No assumed future calls.
        # Use lowest estimated equity across projected layers as a conservative proxy.
        q=min(self.detail['equity'])
        if q*available>=cost:
            self.veto=[self.change,cost,available,q]
            self.change=None
            return 1
        return move
