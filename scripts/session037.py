"""Candidate 037: heads-up opening and blind defence only. Keep 034 postflop."""
from session034 import Session as Base
from learn026 import strength,menu,action_for_slot
from poker_lab.game import Action

class Session(Base):
    def __init__(self,session_id,checkpoint=None):
        if checkpoint is not None:
            if checkpoint['version']!=37:raise ValueError('Wrong candidate')
            checkpoint=dict(checkpoint,version=34)
        super().__init__(session_id,checkpoint)
    def checkpoint(self):
        return dict(super().checkpoint(),version=37)
    def act(self,s):
        a=super().act(s)
        if s.street or self.key is not None:return a
        q=strength(s,512)
        p=s.current_player()
        top=max(s._contributions)/s.spec.big_blind
        if not s.history and p==1:
            if q<.40:return Action('fold')
            if q>=.46 and 2 in menu(s):return action_for_slot(s,2)
        if len(s.history)==1 and p==0 and 1<top<=3:
            if q<.415:return Action('fold')
            if q>=.605 and 2 in menu(s):return action_for_slot(s,2)
        if top>=9 and q<.565 and 0 in menu(s):return Action('fold')
        return a
