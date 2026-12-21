"""One two-player academic session per opponent. Return units are big blinds."""
from adapt028 import Learner
from learn026 import policy,seed,P,json
import math

class Session:
    def __init__(self,session_id,checkpoint=None):
        self.table=json.loads((P(__file__).resolve().parents[1]/'research/dolly2-026/policy.json').read_text())
        self.agent=Learner()
        self.session_id=session_id
        self.index=0
        self.arm=None
        if checkpoint is not None:
            if checkpoint['session']!=session_id:raise ValueError('Wrong session')
            self.index=checkpoint['index']
            self.agent.count=list(checkpoint['counts'])
            self.agent.net=list(checkpoint['returns_bb'])
            if len(self.agent.count)!=2 or len(self.agent.net)!=2 or any(type(n)!=int or n<0 for n in self.agent.count) or sum(self.agent.count)>self.index:
                raise ValueError('Invalid decision counts')
            for n,x in zip(self.agent.count,self.agent.net):
                if not math.isfinite(x) or abs(x)>200*n:raise ValueError('Invalid payout')
    def begin(self):
        if self.arm is not None:raise RuntimeError('Previous hand pending')
        self.arm=self.agent.choose(seed('session',self.session_id,self.index))
        self.mode=None
        self.step=0
    def act(self,state):
        if self.arm is None:raise RuntimeError('Call begin first')
        b=state.spec.big_blind
        if b%2 or state.spec.stack!=200*b or 2*state.spec.small_blind!=b:raise ValueError('Unsupported blind structure')
        u=seed('session-policy',self.session_id,self.index,self.step)
        a,self.mode,_=policy(state,u,self.table if self.arm else {},self.mode)
        self.step+=1
        return a
    def finish(self,net_bb):
        if self.arm is None:raise RuntimeError('No active hand')
        if not math.isfinite(net_bb) or abs(net_bb)>200:raise ValueError('Invalid result')
        if self.mode is not None:self.agent.update(self.arm,net_bb)
        self.index+=1
        self.arm=None
    def checkpoint(self):
        if self.arm is not None:raise RuntimeError('Finish hand before saving')
        return dict(session=self.session_id,index=self.index,counts=list(self.agent.count),returns_bb=list(self.agent.net))
