"""Frozen real 076 and RC040, full-game heads-up bridge.
Only hero cards, public contributions/history and legal bounds reach Dolly.
"""
import numpy as np
from dolly076 import Dolly076
from dolly_final import DollyFinal
from audit_frozen_final import FrozenFinal
from poker_lab.game import Action
from poker_lab.slumbot import parse_action_history
STREET=(0,3,4,5)

class Candidate:
    def __init__(self,version,name):
        assert version in ('final','frozen','076')
        self.version=version
        self.bot=DollyFinal(2,name) if version=='final' else FrozenFinal(2,name) if version=='frozen' else Dolly076(2,name)
    def start(self,seat,spec):
        self.seat=seat
        self.ids=('D','R') if seat==0 else ('R','D')
        self.spec=spec
        if self.version in ('076','final'):self.bot.start(self.ids,[spec.stack]*2,spec.big_blind)
        else:self.bot.begin(seat,[spec.stack]*2,spec.big_blind)
    def history(self,events):
        return [(self.ids[e['player']],STREET[e['street']],0 if e['kind']=='fold' else 1 if e['kind']=='call' else 3 if e['all_in'] else 2) for e in events]
    def public_events(self,s):
        paid=[s.spec.big_blind,s.spec.small_blind]
        out=[]
        for e in s.history:
            p=e['player'];before=max(paid)
            paid[p]+=e['paid']
            slot=0 if e['kind']=='fold' else 1 if e['kind']=='call' else 3 if e['all_in'] else 2
            out.append((p,STREET[e['street']],slot,int(e['paid']),int(e['pot_before']),max(0,int(paid[p]-before)) if slot>=2 else 0))
        assert paid==list(s._contributions)
        return out
    def act(self,s):
        assert self.seat==s.current_player()
        raw=np.asarray(s.raw.information_state_tensor())
        h=tuple(map(int,np.flatnonzero(raw[2:54])))
        b=tuple(map(int,np.flatnonzero(raw[54:106])))
        assert len(h)==2 and len(b)==STREET[s.street]
        # Cross-check the public card mapping against the engine.
        assert set(h)==set(s.deck[self.seat*2:self.seat*2+2])
        assert set(b)==set(s.deck[4:4+len(b)])
        c=list(map(int,s._contributions))
        fold,call,low,high=s._legal()
        slots={}
        if fold:slots[0]=Action('fold')
        if call:slots[1]=Action('call')
        if low is not None:
            target=sum(c)+2*max(c)-c[self.seat]
            if low<=target<high:slots[2]=Action('raise_to',target-s._street_start[self.seat])
            slots[3]=Action('raise_to',high-s._street_start[self.seat])
        if self.version in ('final','frozen'):
            targets={k:(a.amount+s._street_start[self.seat] if k>=2 else None) for k,a in slots.items()}
            slot,target=self.bot.reviewed(h,b,set(),c,targets,self.history(s.history),low,public_events=self.public_events(s)) if self.version=='final' else self.bot.reviewed(h,b,set(),c,targets,self.history(s.history),low)
            if target is not None:return Action('raise_to',target-s._street_start[self.seat])
        elif self.version=='076':
            slot=self.bot.action(h,b,set(),c,list(slots),self.history(s.history))
            assert self.bot.edit076 is None
        else:slot=self.bot.decide(h,b,set(),c,list(slots))
        assert slot in slots
        return slots[slot]
    def finish(self,net,events=None,protocol=None):
        if self.version in ('076','final'):
            if protocol is None:hist=self.history(events)
            else:
                hist=[];street=-1;actor=None
                for e in parse_action_history(protocol):
                    if e.street!=street:street=e.street;actor=1 if street==0 else 0
                    hist.append((self.ids[actor],STREET[street],0 if e.code=='f' else 2 if e.code=='b' else 1))
                    actor=1-actor
            self.bot.end(net,hist)
        else:self.bot.finish(net)
        assert self.bot.seat is None
