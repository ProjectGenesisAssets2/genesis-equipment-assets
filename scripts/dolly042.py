"""Use learned opening alternatives only after large visible preflop shoves."""
from dolly040 import Table as Frozen,settle

class Table(Frozen):
    def __init__(self,n,identity,memory=None):
        if memory is not None:
            if memory['version']!=42 or memory['mode']!='observed':
                raise ValueError('Wrong model')
            memory=dict(memory,version=40,mode='frozen')
        super().__init__(n,identity,memory)
        self.remaining=memory['remaining'] if memory else 0
        if type(self.remaining)!=int or not 0<=self.remaining<=100:
            raise ValueError('Invalid horizon')
        self.learned=self.rules

    def begin(self,seat,stacks,bb):
        super().begin(seat,stacks,bb)
        self.rules=self.learned if self.remaining else {}
        self.signal=False

    def decide(self,hole,board,folded,paid,legal):
        first=self.exposure is None
        a=super().decide(hole,board,folded,paid,legal)
        if first and not board:
            self.signal=any(i!=self.seat and v==self.stacks[i] and v>=15*self.bb
                            and max(x for j,x in enumerate(paid) if j!=i)<=self.bb for i,v in enumerate(paid))
        return a

    def finish(self,net):
        super().finish(net)
        self.remaining=100 if self.signal else max(0,self.remaining-1)

    def checkpoint(self):
        return dict(super().checkpoint(),version=42,mode='observed',remaining=self.remaining)
