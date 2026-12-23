from learn062 import *
from collections import deque
class Selective(Player):
    """Match frequent minimum opens with observed half-pot continuation bets."""
    def __init__(self,name,table):
        super().__init__(name,rules)
        self.table062=table
        self.opens=deque(maxlen=80)
        self.replies=deque(maxlen=60)
    def begin(self):
        super().begin()
        self.edit062=None
        self.opened=None
        self.probe=False
        self.half=False
        self.active=(len(self.opens)>=16 and sum(self.opens)>=.7*len(self.opens)
                     and len(self.replies)>=10 and sum(self.replies)>=.35*len(self.replies))
    def act(self,s):
        if s.current_player()==0 and not s.street and len(s.history)==1:
            self.opened=int(s._contributions[1]==2*s.spec.big_blind)
        if self.probe and s.street==1 and len(s.history)==4:
            c=context(s)
            self.half=2*c.cost==sum(c.paid)-c.cost
        m=super().act(s)
        key,opts=decide(s,m)
        if not opts:return m
        name=self.table062.get(key)
        if self.active and name in opts:
            self.edit062=key
            return opts[name]
        self.probe=True
        return m
    def finish(self,v):
        if self.opened is not None:self.opens.append(self.opened)
        if self.probe:self.replies.append(int(self.half))
        super().finish(v)
