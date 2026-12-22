"""HU 045 opening and 046 re-raise response overlays on frozen 044."""
from session043 import Session as Previous,Action,strength
import bisect

def bucket(s):
    return str(bisect.bisect_right([.37,.43,.49,.55,.61,.68],strength(s,512)))
def opening(s,key):
    if key=='fold':return Action('fold')
    if key=='limp':return Action('call')
    return Action('raise_to',int(key)*s.spec.big_blind//2)
def response(s):
    return str(bisect.bisect_right([4,9,16],max(s._contributions)/s.spec.big_blind))
class Session(Previous):
    def __init__(self,name,model,version,plan):
        super().__init__(name,model,version)
        self.plan=plan
    def begin(self):
        super().begin()
        self.key45=None;self.open45=None;self.def46=None
        self.openEdit=self.defEdit=0
    def act(self,s):
        move=super().act(s)
        if s.street or s.current_player()!=1:return move
        if not s.history and move.kind=='call':
            self.key45=bucket(s)
            self.open45=self.plan['open'].get(self.key45,'limp')
            if self.open45!='limp':
                self.openEdit=1
                return opening(s,self.open45)
        if len(s.history)==2 and self.key45 is not None and move.kind=='call' and max(s._contributions)>s._contributions[1]:
            self.def46='/'.join((self.key45,self.open45,response(s)))
            if (self.version==46 or (self.version==47 and max(s._contributions)==3*s.spec.big_blind)) and self.def46 in self.plan['defend']:
                self.defEdit=1
                return Action('fold')
        return move
