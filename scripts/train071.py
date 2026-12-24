"""071: choose the whole-hand policy using only completed public betting sequences."""
from train070 import *
from collections import deque
full=json.loads(Path('research/dolly2-070/policy070.json').read_text())
post={k:v for k,v in full.items() if not k.startswith('0.')}
# window of last opponent SB actions, minimum observations, limp fraction,
# maximum limp-reraise fraction, postflop activation (always or gated)
plans=[(32,8,.50,.40,True),(48,12,.67,.25,True),(32,8,.50,.40,False),(48,12,.67,.25,False),(20,6,.76,.20,False)]
class Adapt071(Plan070):
    def __init__(self,name,params):
        super().__init__(name,{})
        self.params071=params
        self.public071=deque(maxlen=params[0])
    def begin(self):
        super().begin()
        window,minimum,threshold,cap,always=self.params071
        n=len(self.public071)
        limps=sum(x=='call' for x,y in self.public071)
        responses=[y for x,y in self.public071 if y is not None]
        # Smooth response frequencies until there are several observed responses.
        rr=(1+responses.count('raise_to'))/(6+len(responses))
        self.mode071=n>=minimum and limps>=threshold*n and rr<=cap
        self.table070=full if self.mode071 else (post if always else {})
    def observe071(self,seat,hist):
        if seat!=0:return
        opening=hist[0]['kind']
        reply=None
        if opening=='call' and hist[1]['kind']=='raise_to':
            assert len(hist)>=3 and hist[2]['street']==0
            reply=hist[2]['kind']
        self.public071.append((opening,reply))

def play071(a,initial,i,t,seat,rc=None):
    s=initial.clone()
    a.begin()
    if rc:rc.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
    j=0
    jam=False
    while not s.is_terminal():
        if s.current_player()==seat:
            m=a.act(s)
            if m.kind=='raise_to':
                c=context(s)
                to=m.amount+s._street_start[seat]
                assert c.low<=to<=min(c.effective,c.high)
                if to==c.effective:
                    jam=True
                    assert to-c.current<=c.pot or strength(s,512)>=.8
            s.apply_action(m)
        else:
            if rc:s.apply_action(rc.act(s))
            else:oppose(s,i,j,t)
            j+=1
    assert sum(s.returns())==0
    v=s.returns()[seat]/spec.big_blind
    if isinstance(a,Adapt071):a.observe071(seat,s.history)
    a.finish(v)
    if rc:rc.table.finish(-v*spec.big_blind)
    return [v,getattr(a,'mode071',False),getattr(a,'edit070',None),jam]

def agent071(name,p):
    if p=='066':return RangeBot(name,weights)
    if p=='070':return Plan070(name,full)
    return Adapt071(name,p)

if __name__=='__main__':
    j=int(os.environ['SHARD'])
    rows=[]
    for z in range(5):
        name=f'train071-{j}-{z}'
        agents=[agent071(name,p) for p in ['066','070',*plans]]
        for h in range(1000):
            i=40000000+j*5000+z*1000+h
            t=(0,1,4,5,10,11,12)[(j+z+(h//200 if z>=3 else 0))%7]
            initial=HoldemState.new(1702600000+i,spec)
            vals=[play071(a,initial,i,t,(j+h)%2) for a in agents]
            prior=(h+int(j%2==0))//2
            for a,p,r in zip(agents[2:],plans,vals[2:]):
                assert len(a.public071)==min(p[0],prior+int((j+h)%2==0))
                if prior<p[1]:assert not r[1]
            rows.append([i,t,z,h,[r[0] for r in vals],[int(r[1]) for r in vals]])
    Path('train071.json').write_text(json.dumps(rows))
