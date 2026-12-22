"""Standalone experimental HU session. Original model, checkpoint tagged as 44."""
from pathlib import Path
from session043 import Session as Trained, Base
from poker_lab.slumbot import state_from_response, encode_action
import json, math

class Session(Trained):
    def __init__(self,name,checkpoint=None):
        if not isinstance(name,str) or not name:raise ValueError('Opaque ID required')
        if checkpoint is not None:
            if checkpoint['version']!=44:raise ValueError('Wrong checkpoint')
            checkpoint=dict(checkpoint,version=34)
        Base.__init__(self,name,checkpoint)
        self.model=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-043/policy.json').read_text())
        self.version=44
    def checkpoint(self):
        return dict(super().checkpoint(),version=44)

class HeadsUp:
    def __init__(self,name,checkpoint=None):
        self.bot=Session(name,checkpoint)
        self.seat=None
    def begin(self,seat):
        if type(seat)!=int or seat not in (0,1):raise ValueError('Seat')
        self.bot.begin()
        self.seat=seat
        self.previous=None
    def decide(self,hole,board,history):
        if self.seat is None:raise RuntimeError('No active hand')
        if not isinstance(history,str) or (self.previous is not None and not history.startswith(self.previous)):
            raise ValueError('Unexpected history')
        state=state_from_response(dict(client_pos=self.seat,hole_cards=list(hole),board=list(board),action=history))
        if state.is_terminal() or state.current_player()!=self.seat:raise ValueError('Not your turn')
        token=encode_action(self.bot.act(state),facing_bet=state._contributions[self.seat]<max(state._contributions))
        self.previous=history+token
        return token
    def finish(self,net_bb):
        if self.seat is None or not math.isfinite(net_bb) or abs(net_bb)>200:raise ValueError('Invalid result')
        self.bot.finish(net_bb)
        self.seat=None
    def checkpoint(self):return self.bot.checkpoint()
