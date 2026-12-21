"""Academic equal-stack inference. The caller supplies one decision at a time."""
from multi035 import Multi
class Dolly:
    def __init__(self,players,session_id,checkpoint=None):
        if type(players)!=int or players not in range(2,11):raise ValueError('2 to 10 players')
        if not isinstance(session_id,str) or not session_id:raise ValueError('Expected opaque session identifier')
        self.players=players
        self.session_id=session_id
        if checkpoint is not None and (checkpoint['players']!=players or checkpoint['session']!=session_id or checkpoint['release']!=35):
            raise ValueError('Mismatched checkpoint')
        self.hand=None
        self.index=checkpoint['index'] if checkpoint else 0
        if type(self.index)!=int or self.index<0:raise ValueError('Invalid hand count')
        if players==2:
            from session034 import Session
            self.model=Session(session_id,checkpoint['memory'] if checkpoint else None)
            if self.model.index!=self.index:raise ValueError('Inconsistent memory')
        else:
            self.model=Multi.load(players)
    def begin(self,seat):
        if self.hand is not None or type(seat)!=int or seat not in range(self.players):raise ValueError('Hand or seat')
        if self.players==2:self.model.begin()
        self.hand=seat
    def decide(self,hole,board,*,history=None,folded=None,paid=None,legal=None):
        if self.hand is None:raise RuntimeError('No hand')
        if self.players==2:
            from poker_lab.slumbot import state_from_response,encode_action
            if not isinstance(history,str) or any(v is not None for v in (folded,paid,legal)):raise ValueError('Expected HU history')
            s=state_from_response(dict(client_pos=self.hand,hole_cards=list(hole),board=list(board),action=history))
            a=self.model.act(s)
            return encode_action(a,facing_bet=s._contributions[self.hand]<max(s._contributions))
        if history is not None or any(v is None for v in (folded,paid,legal)):raise ValueError('Expected FCPA view')
        return self.model.decide(hole,board,self.hand,folded,paid,legal)
    def finish(self,net_bb):
        if self.hand is None:raise RuntimeError('No hand')
        if not -200<=net_bb<=200*(self.players-1):raise ValueError('Invalid payout')
        if self.players==2:self.model.finish(net_bb)
        self.index+=1
        self.hand=None
    def checkpoint(self):
        if self.hand is not None:raise RuntimeError('Active hand')
        return dict(release=35,players=self.players,index=self.index,session=self.session_id,
                    memory=self.model.checkpoint() if self.players==2 else None)
