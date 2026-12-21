"""Persist one selector per heads-up opponent. No private opponent cards or identifiers needed."""
from session028 import Session as Base
from selector030 import Selector

class Session(Base):
    def __init__(self,session_id,checkpoint=None):
        super().__init__(session_id)
        if checkpoint is None:
            self.agent=Selector()
        else:
            if checkpoint['version']!=30 or checkpoint['session']!=session_id:
                raise ValueError('Wrong version or session')
            self.agent=Selector(checkpoint['selector'])
            self.index=checkpoint['index']
            if type(self.index)!=int or self.index!=self.agent.n:
                raise ValueError('Invalid hand count')

    def checkpoint(self):
        if self.arm is not None:raise RuntimeError('Finish hand before saving')
        return dict(version=30,session=self.session_id,index=self.index,selector=self.agent.checkpoint())

    def begin(self):
        if self.arm is not None:raise RuntimeError('Previous hand pending')
        self.arm=0
        self.key=None
        self.step=0

    def act(self,state):
        from learn026 import seed,option,action_for_slot
        if self.arm is None:raise RuntimeError('Call begin first')
        b=state.spec.big_blind
        if b%2 or state.spec.stack!=200*b or 2*state.spec.small_blind!=b:raise ValueError('Unsupported blind structure')
        u=seed('session-policy',self.session_id,self.index,self.step)
        slot,k=option(state,u)
        if k:
            if self.key is None:
                self.key=k
                self.arm=self.agent.choose_key(k)
            if self.arm:slot=2
        self.step+=1
        return action_for_slot(state,slot)

    def finish(self,net_bb):
        if self.arm is None:raise RuntimeError('No active hand')
        self.agent.observe(self.key,self.arm,net_bb)
        self.index+=1
        self.arm=None
