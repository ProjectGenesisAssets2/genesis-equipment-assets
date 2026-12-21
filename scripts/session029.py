"""Persist one selector per heads-up opponent. No private opponent cards or identifiers needed."""
from session028 import Session as Base
from selector029 import Selector

class Session(Base):
    def __init__(self,session_id,checkpoint=None):
        super().__init__(session_id)
        if checkpoint is None:
            self.agent=Selector()
        else:
            if checkpoint['version']!=29 or checkpoint['session']!=session_id:
                raise ValueError('Wrong version or session')
            self.agent=Selector(checkpoint['selector'])
            self.index=checkpoint['index']
            if type(self.index)!=int or self.index<self.agent.n:
                raise ValueError('Invalid hand count')

    def checkpoint(self):
        if self.arm is not None:raise RuntimeError('Finish hand before saving')
        return dict(version=29,session=self.session_id,index=self.index,selector=self.agent.checkpoint())
