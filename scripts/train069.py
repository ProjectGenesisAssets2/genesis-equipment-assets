"""Dolly 069. Evaluate incremental sizing choices against frozen 066."""
from train066 import *
from dolly_behavior060 import review
import copy,bisect
weights=json.loads(Path('research/dolly2-066/policy066.json').read_text())

def options069(s,m):
    if m.kind=='fold':return None,{}
    c=context(s)
    if c.low is None:return None,{}
    old=m.amount+s._street_start[c.hero] if m.kind=='raise_to' else c.current
    jam=old==c.effective
    if not s.street and not jam:return None,{}
    if m.kind=='call' and c.cost:return None,{}
    q=float(strength(s,512))
    if not jam and q<.70:return None,{}
    band=bisect.bisect_right([.70,.85,.95,.99],q)
    tag='jam' if jam else ('check' if m.kind=='call' else ('raise' if c.cost else 'bet'))
    key=f'{s.street}.{tag}.{band}'
    opts={}
    if m.kind=='raise_to' and c.can_call:opts['call' if c.cost else 'check']=Action('call')
    if c.cost and c.can_fold:opts['fold']=Action('fold')
    for name,n in [('quarter',1),('half',2),('threequarters',3),('pot',4),('large',6),('jam',0)]:
        to=c.current+c.pot*n//4 if n else c.effective
        if to==old or not c.low<=to<=min(c.effective,c.high):continue
        if n and to==c.effective:continue
        if review(c,'raise_to',to,q).target!=to:continue
        if not n and q<.8:continue
        move=Action('raise_to',to-s._street_start[c.hero])
        if move not in opts.values():opts[name]=move
    return key,opts

class Attack(RangeBot):
    def __init__(self,name,table):
        super().__init__(name,weights)
        self.table069=table
    def begin(self):
        super().begin()
        self.edit069=None
    def act(self,s):
        m=super().act(s)
        if self.edit069:return m
        k,opts=options069(s,m)
        a=self.table069.get(k)
        if a not in opts:return m
        self.edit069=[k,a]
        return opts[a]

def continuation(s,a,i,t,seat,j):
    while not s.is_terminal():
        if s.current_player()==seat:s.apply_action(a.act(s))
        else:
            oppose(s,i,j,t)
            j+=1
    assert sum(s.returns())==0
    return s.returns()[seat]/spec.big_blind

def train(shard):
    rows=[]
    for z,t in enumerate((0,1,5,10,11,12)):
        a=RangeBot(f'train069-{shard}-{t}',weights)
        for h in range(z,10000,6):
            seat=(h//6+shard)%2
            i=19000000+10000*shard+h
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            j=0
            obs=[]
            while not s.is_terminal():
                if s.current_player()!=seat:
                    oppose(s,i,j,t)
                    j+=1
                    continue
                m=a.act(s)
                k,opts=options069(s,m)
                if opts and (not obs or '.jam.' in k):
                    vals={}
                    for name,move in opts.items():
                        b=s.clone()
                        b.apply_action(move)
                        vals[name]=continuation(b,copy.deepcopy(a) if not b.is_terminal() else a,i,t,seat,j)
                        if name=='fold':assert vals[name]==-s._contributions[seat]/spec.big_blind
                    obs.append([i,t,k,vals])
                s.apply_action(m)
            assert sum(s.returns())==0
            v=s.returns()[seat]/spec.big_blind
            a.finish(v)
            rows.extend(o+[v] for o in obs)
    Path('train069.json').write_text(json.dumps(rows))
if __name__=='__main__':train(int(os.environ['SHARD']))
