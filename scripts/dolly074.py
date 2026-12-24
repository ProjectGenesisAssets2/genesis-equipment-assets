"""Dolly 074. Preserve 073 preflop and allow one multiway intervention after it."""
from adapter073 import Dolly073
from pathlib import Path
import json,bisect
class Dolly074(Dolly073):
    def __init__(self,n,name,snapshot=None,policy=None):
        super().__init__(n,name,snapshot)
        self.post=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-074/policy074.json').read_text()) if policy is None else policy
    def start(self,ids,stacks,bb):
        super().start(ids,stacks,bb)
        self.seen074=set()
        self.samples=[]
        self.change=None
        self.turns=0
    def action(self,hole,board,folded,paid,legal,history):
        self.turns+=1
        if not board:return super().action(hole,board,folded,paid,legal,history)
        base=self.decide(hole,board,folded,paid,legal)
        if self.change or self.n-len(folded)<3:return base
        street=len(board)
        facing=int(paid[self.seat]<max(paid))
        if (street,facing) in self.seen074:return base
        self.seen074.add((street,facing))
        tag,x,opts=self.inputs(hole,board,folded,paid,legal,self.ids,history,base)
        if not opts:return base
        q=x[3]
        rank=bisect.bisect_right([.12,.25,.45,.65,.85],q)
        key=f'{street}.{facing}.{base}.{rank}'
        # Texture and exposure are public. Do not expose future cards.
        ranks=[i//4 for i in board]
        suits=[i%4 for i in board]
        x.extend([float(len(set(ranks))<street),float(max(suits.count(i) for i in suits)>=3),
                  float(sum(st==street and a>=2 for _,st,a in history)),float(len(self.detail['pots'])>1),
                  q**2,q**3,float(len(set(ranks))<street)*q])
        self.samples.append([self.turns,key,x,opts])
        proposal=self.post.get(key)
        if proposal not in opts:return base
        self.change=[self.turns,key,proposal,self.n-len(folded),len(self.detail['pots'])]
        assert proposal in legal and proposal!=3
        return proposal
