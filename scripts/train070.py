"""070: evaluate one policy deviation at a time through terminal payout."""
from train069 import *

def choices070(s,m):
    c=context(s)
    if m.kind=='fold' or c.low is None:return None,{}
    old=m.amount+s._street_start[c.hero] if m.kind=='raise_to' else c.current
    if old==c.effective:return None,{}
    q=float(strength(s,512))
    street=s.street
    paid=c.paid[c.hero]
    if not street:
        line=('open' if len(s.history)==0 else 'limp' if c.cost==0 else 'def' if c.current<=4*c.bb else 'three' if c.current<=12*c.bb else 'four')
        band=bisect.bisect_right([.40,.50,.60,.70],q)
    else:
        line=('facing' if c.cost else 'free')+str(int(paid>=6*c.bb))
        band=bisect.bisect_right([.35,.55,.70,.85,.95],q)
    tag='r' if m.kind=='raise_to' else 'c'
    key=f'{street}.{c.hero}.{line}.{tag}.{band}'
    opts={}
    if c.cost and c.can_fold:opts['fold']=Action('fold')
    if m.kind=='raise_to' and c.can_call:opts['call' if c.cost else 'check']=Action('call')
    if not street:
        sizes=[('open2',2*c.bb),('open3',3*c.bb)] if line in ('open','limp') else [('threebet',3*c.current)]
    elif c.cost:
        sizes=[('half',c.current+c.pot//2)] if q>=.55 else []
    else:
        sizes=[('third',c.current+c.pot//3),('pot',c.current+c.pot)]
    for name,to in sizes:
        if to==old or not c.low<=to<min(c.high,c.effective):continue
        if review(c,'raise_to',to,q).target!=to:continue
        opts[name]=Action('raise_to',to-s._street_start[c.hero])
    return key,opts

class Plan070(RangeBot):
    def __init__(self,name,table):
        super().__init__(name,weights)
        self.table070=table
    def begin(self):
        super().begin()
        self.stages=set()
        self.edit070=None
    def act(self,s):
        m=super().act(s)
        if self.edit070 or s.street in self.stages:return m
        k,opts=choices070(s,m)
        if not opts:return m
        self.stages.add(s.street)
        name=self.table070.get(k)
        if name not in opts:return m
        self.edit070=[k,name]
        return opts[name]

def train070(shard):
    rows=[]
    for z,t in enumerate((0,1,5,10,11,12)):
        a=RangeBot(f'train070-{shard}-{t}',weights)
        for h in range(z,5000,6):
            seat=(h//6+shard)%2
            i=30000000+shard*5000+h
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            j=0
            obs=[]
            stages=set()
            while not s.is_terminal():
                if s.current_player()!=seat:
                    oppose(s,i,j,t)
                    j+=1
                    continue
                m=a.act(s)
                if s.street not in stages and (s.street or (h//12+shard)%4==0):
                    k,opts=choices070(s,m)
                    if opts:
                        stages.add(s.street)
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
    Path('train070.json').write_text(json.dumps(rows))
if __name__=='__main__':train070(int(os.environ['SHARD']))
