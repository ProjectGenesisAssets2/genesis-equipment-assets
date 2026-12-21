"""Turn response model. Inputs are own and board cards, public actions and previous outcomes."""
from session032 import Session as Base
from learn026 import P,json,strength
from poker_lab.game import Action
import math

class Session(Base):
    def __init__(self,session_id,checkpoint=None,weights=None):
        if checkpoint is not None:
            if checkpoint['version']!=34:raise ValueError('Version')
            checkpoint=dict(checkpoint,version=32)
        super().__init__(session_id,checkpoint)
        self.trends=list(checkpoint['trends']) if checkpoint else [.35,.25,.30]
        if len(self.trends)!=3 or any(not 0<=v<=1 for v in self.trends):raise ValueError('Trends')
        self.weights=weights if weights is not None else json.loads((P(__file__).resolve().parents[1]/'research/dolly2-034/policy.json').read_text())
    def checkpoint(self):
        return dict(super().checkpoint(),version=34,trends=self.trends.copy())
    def begin(self):
        super().begin()
        self.features=None;self.skip=False;self.responses={}
    def act(self,s):
        p=s.current_player()
        for e in s.history:
            if e['player']!=p:self.responses[e['street']]=int(e['kind']=='raise_to')
        move=super().act(s)
        if s.street==2 and self.changed and self.features is None:
            q=strength(s,512)
            c=s._contributions
            assert c[0]==c[1]
            self.size=sum(c)/s.spec.big_blind
            x=[1.,float(p),float(any(e['street']==1 and e['kind']=='raise_to' for e in s.history)),
               math.log2(self.size/4),q-.4,(q-.4)**2,float(q<.25),float(q>.55)]
            z=[1.]+[5*(v-m) for v,m in zip(self.trends,(.35,.25,.30))]
            self.features=[a*b for a in x for b in z]
            if self.weights:
                assert len(self.features)==len(self.weights)
                if sum(a*b for a,b in zip(self.features,self.weights))<0:
                    self.skip=True
                    return Action('call')
        return move
    def finish(self,net_bb):
        super().finish(net_bb)
        for i,value in enumerate((self.responses.get(0,0),self.responses.get(1),int(net_bb>0))):
            if value is not None:self.trends[i]+=.04*(value-self.trends[i])
