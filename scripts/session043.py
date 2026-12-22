"""Heads-up challenger. Only public betting, own cards and board during play."""
from session034 import Session as Base
from learn026 import strength,np,menu,action_for_slot
from poker_lab.game import Action
import bisect

def context(s,move):
    p=s.current_player()
    if s.street<2 or any(e['player']==p and e['street']==s.street for e in s.history):return
    c=s._contributions
    pay=max(c)-c[p]
    q=strength(s,512)
    raises=[e for e in s.history if e['player']!=p and e['kind']=='raise_to']
    earlier=sum(e['street']<s.street for e in raises)
    odds=pay/(sum(c)+pay)
    pot=(sum(c)+pay)/s.spec.big_blind
    x=[1,q,q*q,max(0,q-.5),max(0,q-.85),p,min(2,earlier),int(earlier>0),
       int(any(e['street']==s.street-1 for e in raises)),int(pay>0),odds,
       np.log2(pot/4),int(pay+c[p]==s.spec.stack),int(s.street==3)]
    features=x+[a*b for a in x[5:] for b in (q,q*q)]
    if pay:
        if move.kind=='raise_to':return
        alt=Action('call') if move.kind=='fold' else Action('fold')
    elif move.kind=='raise_to':alt=Action('call')
    elif 2 in menu(s):alt=action_for_slot(s,2)
    else:return
    key='.'.join(map(str,[s.street,move.kind,int(pay>0),bisect.bisect_right([.25,.5,.7,.85,.95],q)]))
    return key,features,alt,pot

class Session(Base):
    def __init__(self,name,model,version=43):
        super().__init__(name)
        self.version=version
        self.model=model
    def begin(self):
        super().begin()
        self.edits=0
        self.scores=[]
    def act(self,s):
        move=super().act(s)
        if self.version==43 and s.street!=3:return move
        row=context(s,move)
        if not row:return move
        key,x,alt,pot=row
        predicted=float(np.clip(np.dot(self.model['w'],x),0,1))
        q=x[1]
        self.scores.append([s.street,q,predicted])
        group=key+'.'+str(int(predicted<q-.1))
        if group in self.model['rules']:
            self.edits+=1
            return alt
        return move
