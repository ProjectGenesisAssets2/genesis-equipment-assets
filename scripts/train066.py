"""Public action conditional showdown equity. No hidden cards in inference."""
from train065 import *
import math
p65=json.loads(Path('research/dolly2-065/policy065.json').read_text())

class RangeBot(Guard):
    def __init__(self,name,model):
        super().__init__(name,p65)
        self.model066=model
        self.pressure066=deque(maxlen=120)
        self.shown066=deque(maxlen=30)
    def begin(self):
        super().begin()
        self.review066=None
        self.observed066=False
        self.faced066=False
    def finish(self,v):
        if self.observed066:self.pressure066.append(int(self.faced066))
        if self.review066 and self.review066['proposed']=='call' and not self.review066['fold']:
            self.shown066.append(float(v>0)+.5*(v==0))
        super().finish(v)
    def act(self,s):
        m=super().act(s)
        if s.street<1:return m
        c=context(s)
        self.observed066=True
        self.faced066 |= bool(c.cost)
        if not c.cost or not c.can_fold or (s.street!=3 and c.current<c.effective):return m
        q=float(strength(s,512))
        price=c.cost/c.pot
        raises=[e['street'] for e in s.history if e['kind']=='raise_to']
        nr=raises.count(s.street)
        ag=(sum(self.pressure066)+8)/(len(self.pressure066)+16)
        won=(sum(self.shown066)+4)/(len(self.shown066)+10)
        z=math.log((q+.002)/(1.002-q))
        jam=int(c.current==c.effective)
        x=[1,z,q,int(s.street==3),int(s.street==2),jam,price*4,int(nr>=2),int(nr>=3),
           min(4,len(raises)-nr),math.log1p(c.cost/c.bb),ag*3,won*3,z*int(nr>=2),z*jam,z*price*4]
        p=None
        if self.model066:
            p=1/(1+math.exp(-sum(a*b for a,b in zip(x,self.model066['weights'],strict=True))))
        fold=bool(p is not None and m.kind=='call' and c.cost>=6*c.bb and p+self.model066['margin']<price)
        self.review066=dict(x=x,price=price,q=q,p=p,proposed=m.kind,fold=fold,paid=c.paid[c.hero]/c.bb,cost=c.cost/c.bb)
        return Action('fold') if fold else m

def oppose(s,i,j,t):
    if t<10:return rival(s,i,j,t)
    if not s.street:return rival(s,i,j,5 if t%2 else 6)
    c=context(s)
    q=strength(s,192)
    u=seed('range066',i,j)/2**32
    tight,bluff={10:(.87,.025),11:(.79,.15),12:(.92,.01),13:(.84,.065),14:(.9,.035),15:(.76,.20)}[t]
    if c.low is not None and (q>tight+.045*int(c.cost>0) or (q<.42 and u<bluff)):
        f=1 if q<.94 and t%2 else 1.5
        to=min(c.high,max(c.low,c.current+int(f*c.pot)))
        return s.apply_action(Action('raise_to',to-s._street_start[c.hero]))
    if c.cost and q<max(c.cost/c.pot+.1,.40+.05*s.street):return s.apply_action(Action('fold'))
    return s.apply_action(Action('call'))

def play066(a,s,i,t,seat,collect=False):
    a.begin()
    j=0
    obs=None
    while not s.is_terminal():
        if s.current_player()!=seat:
            oppose(s,i,j,t)
            j+=1
            continue
        m=a.act(s)
        if collect and a.review066 is not None:
            b=s.clone()
            b.apply_action(Action('call'))
            assert b.is_terminal()
            v=b.returns()[seat]/spec.big_blind
            obs=[i,t,a.review066,v]
        s.apply_action(m)
    assert sum(s.returns())==0
    v=s.returns()[seat]/spec.big_blind
    a.finish(v)
    return v,obs

if __name__=='__main__':
    j=int(os.environ['SHARD'])
    rows=[]
    for z,t in enumerate((0,1,5,10,11,12)):
        a=RangeBot(f'fit066-{j}-{t}',None)
        for h in range(1500):
            i=14000000+j*9000+z*1500+h
            s=HoldemState.new(1702600000+i,spec)
            v,obs=play066(a,s,i,t,h%2,True)
            if obs:rows.append(obs)
    Path('train066.json').write_text(json.dumps(rows))
