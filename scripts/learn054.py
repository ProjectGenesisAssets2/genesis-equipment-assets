"""Learn after a small-blind limp facing exactly 3 BB, using public frequency and own cards."""
from learn053 import Candidate as Base,P,json,os,HoldemState,spec,Action,strength,menu,action_for_slot
from learn045 import seed,play,rival
from copy import deepcopy
import bisect
river=json.loads(P('research/dolly2-053/policy053.json').read_text())
def band(s):
    return bisect.bisect_right([.37,.43,.49,.55,.61,.68],strength(s,512))
def action(s,a):
    if a=='raise':return Action('raise_to',9*s.spec.big_blind)
    return Action(a)
def public_key(n,r):
    rate=(r+4)/(n+10)
    return bisect.bisect_right([.34,.50],rate)
class Player(Base):
    def __init__(self,name,table=None):
        super().__init__(name,river)
        self.table=table or {}
        self.n=self.r=0
    def begin(self):
        super().begin()
        self.seen=False
        self.context=None
    def act(self,s):
        m=super().act(s)
        if self.key45 is None or self.seen or len(s.history)<2:return m
        self.seen=True
        f=public_key(self.n,self.r)
        self.n+=1
        raised=s.history[1]['kind']=='raise_to'
        self.r+=int(raised)
        if not (raised and s.street==0 and len(s.history)==2 and max(s._contributions)==3*s.spec.big_blind and m.kind in ('call','fold')):return m
        key=f'{f}.{band(s)}.{m.kind}'
        self.context=key
        return action(s,self.table.get(key,m.kind))

def opening(s,i,t,rate):
    # Only the simulated BB sees its own cards.
    if s.is_terminal():return None
    if s._contributions[1]!=2:
        rival(s,i,0,t)
        return None
    strong=strength(s,192)>.58
    if strong or seed('mix054',i)/2**32<rate:
        s.apply_action(Action('raise_to',6))
        return int(not strong)
    s.apply_action(Action('call'))
    return None

def finish(s,a,i,t):
    return play(s,a,i,t,1,1)[0]
def train(j):
    out=[]
    for z,rate in enumerate((.02,.24,.58)):
        for t in (0,1,4):
            a=Player(f'train054-{j}-{z}-{t}')
            for h in range(500):
                i=5600000+j*4500+(z*3+(0,1,4).index(t))*500+h
                s=HoldemState.new(1702600000+i,spec)
                a.begin()
                s.apply_action(a.act(s))
                weak=opening(s,i,t,rate)
                if weak is not None:
                    m=a.act(s)
                    if a.context:
                        values={}
                        for name in ('fold','call','raise'):
                            b=s.clone()
                            b.apply_action(action(b,name))
                            values[name]=finish(b,deepcopy(a),i,t)
                        assert values['fold']==-1
                        out.append([i,t,a.context,weak,values])
                    s.apply_action(m)
                v=finish(s,a,i,t)
                if a.context:assert values[m.kind]==v
                a.finish(v)
    return out
if __name__=='__main__':
    from poker_lab.slumbot import state_from_response
    cards=[r+u for r in '23456789TJQKA' for u in 'cdhs']
    j=int(os.environ['SHARD'])
    bands={}
    for x,h in enumerate(cards):
        if x%16!=j:continue
        for k in cards[x+1:]:
            s=state_from_response(dict(client_pos=1,action='cb300',board=[],hole_cards=[h,k]))
            bands[h+k]=band(s)
    P('train054.json').write_text(json.dumps(dict(rows=train(j),bands=bands)))
