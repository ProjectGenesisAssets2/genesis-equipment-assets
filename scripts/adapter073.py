"""Experimental 073 adapter. IDs follow seats, hero ID is D. Use one instance per table.
Public history contains (id, board_card_count, FCPA action) from the current hand.
Actions 0=fold, 1=check/call, 2=pot, 3=all-in. Host supplies the legal menu after reopening checks.
"""
from dolly073 import Table073
import json
from pathlib import Path

class Dolly073(Table073):
    def __init__(self,n,name,snapshot=None):
        policy=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-073/policy073.json').read_text())
        super().__init__(n,name,policy,snapshot)
    def start(self,ids,stacks,bb):
        if len(ids)!=self.n or len(set(ids))!=self.n or 'D' not in ids:raise ValueError('seat mapping')
        self.ids=tuple(ids)
        self.begin(ids.index('D'),stacks,bb)
        self.stages=set()
        self.changed=False
        self.detail=None
    def action(self,hole,board,folded,paid,legal,history):
        if self.seat is None:raise RuntimeError('no active hand')
        base=super().decide(hole,board,folded,paid,legal)
        if self.changed or len(board) in self.stages:return base
        self.stages.add(len(board))
        tag,x,opts=self.inputs(hole,board,folded,paid,legal,self.ids,history,base)
        choice=self.choose(tag,x,opts)
        if choice is None:return base
        assert choice in legal
        self.changed=True
        return choice
    def end(self,net_chips,history):
        if self.seat is None:raise RuntimeError('no active hand')
        self.finish(net_chips)
        self.observe(self.ids,history)
