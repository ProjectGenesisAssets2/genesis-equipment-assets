"""Frozen first-action rules, with optional table pressure via variable040.Table."""
from variable040 import Table as Adaptive
from variable038 import settle

class Table(Adaptive):
    def __init__(self,n,identity,memory=None):
        if memory is not None:
            if memory.get('mode')!='frozen' or memory.get('pressure')!=.05:
                raise ValueError('Expected frozen checkpoint')
        super().__init__(n,identity,memory)
    def finish(self,net):
        super().finish(net)
        self.pressure=.05
    def checkpoint(self):
        return dict(super().checkpoint(),mode='frozen')
