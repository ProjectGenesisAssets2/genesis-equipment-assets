"""Learn one postflop intervention per deal using public context and matched continuations."""
import os,json,bisect,copy
from pathlib import Path
from train_behavior056 import context,load
load()
from dolly_behavior060 import Mixin,unit
from learn055_sizing import Sizing,HoldemState,spec,strength,Action,rival
from duel055 import RULES
from learn054 import river
class New(Mixin,Sizing):
    def __init__(self,name,mode):
        from learn054 import river
        super().__init__(name,RULES)
        self.size_rules=RULES.copy()
        self.rules=river.copy()
        self.mode=mode
        assert self.rules and not self.size_rules.keys() & self.rules.keys()
from learn043 import Integrated
from learn026 import menu, action_for_slot, np
class RC(Integrated):
    def act(self,s):
        raw=np.asarray(s.raw.information_state_tensor())
        h=list(map(int,np.flatnonzero(raw[2:54])))
        b=list(map(int,np.flatnonzero(raw[54:106])))
        legal=list(menu(s));same=2 in legal and menu(s)[2]==spec.stack
        if same:legal[legal.index(2)]=3
        a=self.table.decide(h,b,set(),list(map(int,s._contributions)),legal)
        return action_for_slot(s,2 if same and a==3 else a)

def options(s,a,m):
    if not s.street or m.kind=='fold' or (s.street==3 and a.edit):return None,{}
    c=context(s)
    if c.low is None or c.pot<=0:return None,{}
    q=strength(s,512)
    if m.kind=='call' and (q<.65 or c.cost):return None,{}
    if m.kind=='raise_to' and m.amount+s._street_start[c.hero]==c.high:return None,{}
    key='.'.join(map(str,[int(a.press060),s.street,int(c.cost>0),int(m.kind=='raise_to'),bisect.bisect_right([.45,.65,.8,.9],q)]))
    opts={}
    if m.kind=='raise_to' and c.can_call:opts['pass']=Action('call')
    for name,num in [('half',1),('pot',2),('value',3),('double',4),('triple',6)]:
        if num>(2 if q<.7 else 3 if q<.8 else 4 if q<.9 else 6):continue
        to=c.current+c.pot*num//2
        if not c.low<=to<=min(c.high,c.effective):continue
        room=c.effective-c.current
        if q<.8 and room>c.pot and to-c.current>room*3//4:continue
        move=Action('raise_to',to-s._street_start[c.hero])
        if move!=m:opts[name]=move
    return key,opts

class Player(New):
    def __init__(self,name,policy):
        super().__init__(name,'low')
        self.policy=policy
    def begin(self):
        super().begin()
        self.checked=False
        self.change=None
    def act(self,s):
        m=super().act(s)
        if self.checked:return m
        k,opts=options(s,self,m)
        if not opts:return m
        self.checked=True
        name=self.policy.get(k)
        if name not in opts:return m
        self.change=k
        return opts[name]

def finish(s,a,b,i,t,seat,step=0,rows=None):
    obs=None
    jams=0
    while not s.is_terminal():
        if s.current_player()!=seat:
            if b is None:rival(s,i,step,t)
            else:s.apply_action(b.act(s))
            step+=1
            continue
        m=a.act(s)
        if rows is not None and obs is None:
            k,opts=options(s,a,m)
            if opts:
                vals={}
                for name,move in opts.items():
                    alt=s.clone()
                    alt.apply_action(move)
                    vals[name]=finish(alt,copy.deepcopy(a),copy.deepcopy(b),i,t,seat,step)[0]
                obs=[i,t,k,vals]
        if m.kind=='raise_to':
            c=context(s)
            to=m.amount+s._street_start[seat]
            assert c.low<=to<=c.high and to-c.current<=3*c.pot
            if to==c.high:
                jams+=1
                assert to-c.current<=c.pot or strength(s,512)>=.8
        s.apply_action(m)
    assert sum(s.returns())==0
    v=s.returns()[seat]/spec.big_blind
    if obs:rows.append(obs+[v])
    return v,jams

def train(j):
    rows=[]
    for z,t in enumerate((0,1,5,6,40)):
        a=New(f'train061-{j}-{t}','low')
        b=RC() if t==40 else None
        for h in range(700):
            i=8600000+j*3500+z*700+h
            s=HoldemState.new(1702600000+i,spec)
            seat=h%2
            a.begin()
            if b:b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
            v,_=finish(s,a,b,i,t,seat,rows=rows)
            a.finish(v)
            if b:b.table.finish(-v*spec.big_blind)
    Path('train061.json').write_text(json.dumps(rows))
if __name__=='__main__':
    unit()
    train(int(os.environ['SHARD']))
