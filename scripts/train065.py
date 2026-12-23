from train064 import *
from learn043 import game,load_agent,hashlib
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))
policy=json.loads(Path('research/dolly2-064/policy064.json').read_text())
assert policy

def choices(s,m):
    if s.street<1 or m.kind=='fold':return None,{}
    c=context(s)
    if c.cost>=6*c.bb and c.cost*5>=c.pot and m.kind=='call' and c.can_fold:
        q=strength(s,512)
        k='def.'+str(int(s.street==3))+'.'+str(bisect.bisect_right([.60,.8,.92,.98],q))
        return k,{'fold':Action('fold')}
    if s.street<2 or c.cost or c.low is None:return None,{}
    q=strength(s,512)
    if q<.9:return None,{}
    k='value.'+str(s.street)+'.'+str(int(q>=.98))
    old=m.amount+s._street_start[c.hero] if m.kind=='raise_to' else c.current
    opts={}
    for name,num in [('pot',2),('large',3),('double',4)]:
        to=min(c.current+c.pot*num//2,c.effective,c.high)
        if to>old and to>=c.low and (to<c.effective or q>=.98):
            opts[name]=Action('raise_to',to-s._street_start[c.hero])
    return k,opts

class Guard(Respond):
    def __init__(self,name,table):
        super().__init__(name,policy)
        self.table065=table
    def begin(self):
        super().begin()
        self.seen065=False
        self.edit065=None
    def act(self,s):
        m=super().act(s)
        if self.seen065:return m
        k,opts=choices(s,m)
        if not opts:return m
        self.seen065=True
        a=self.table065.get(k)
        if a not in opts:return m
        self.edit065=k
        return opts[a]

def train(j):
    rows=[]
    for z,t in enumerate((0,1,4,5,6)):
        a=Respond(f'train065-{j}-{t}',policy)
        for h in range(1000):
            i=12000000+j*5000+z*1000+h
            s=HoldemState.new(1702600000+i,spec)
            seat=h%2
            a.begin()
            step=0
            obs=None
            while not s.is_terminal():
                if s.current_player()!=seat:
                    rival(s,i,step,t)
                    step+=1
                    continue
                m=a.act(s)
                if obs is None:
                    k,opts=choices(s,m)
                    if opts:
                        vals={}
                        for name,v in opts.items():
                            b=s.clone()
                            b.apply_action(v)
                            vals[name]=finish(b,copy.deepcopy(a),None,i,t,seat,step)[0]
                            if name=='fold':assert vals[name]==-s._contributions[seat]/spec.big_blind
                        obs=[i,t,k,vals]
                s.apply_action(m)
            assert sum(s.returns())==0
            v=s.returns()[seat]/spec.big_blind
            if obs:rows.append(obs+[v])
            a.finish(v)
    Path('train065.json').write_text(json.dumps(rows))
if __name__=='__main__':train(int(os.environ['SHARD']))
