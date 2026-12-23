"""Matched flop choices versus frequent min-openers. Synthetic opposition only."""
from learn061 import *
from learn026 import seed
rules=json.loads(Path('research/dolly2-061/policy061.json').read_text())

def decide(s,m):
    if s.street!=1 or s.current_player()!=0 or s._street_start[0]!=2*s.spec.big_blind:return None,{}
    c=context(s)
    if c.cost or len(s.history)!=2 or m.kind!='call':return None,{}
    q=strength(s,512)
    group=str(bisect.bisect_right([.25,.4,.55,.7,.8,.9],q))
    opts={}
    for name,f in [('quarter',1),('half',2),('pot',4)]:
        to=c.pot*f//4
        if c.low is not None and c.low<=c.current+to<=c.high:
            opts[name]=Action('raise_to',to)
    return group,opts

def opponent(s,i,j,t):
    c=context(s)
    q=strength(s,128)
    u=seed('profile062',i,j)/2**32
    if not s.history:
        return s.apply_action(Action('raise_to',4) if q>.37 or u<.4 else Action('fold'))
    if s.street==1 and not c.cost and len(s.history)==3:
        if q>.59 or u<(.22,.35,.45,.30,.38)[t]:
            return s.apply_action(Action('raise_to',4))
        return s.apply_action(Action('call'))
    if s.street==1 and c.cost and len(s.history)==3:
        threshold=max(c.cost/c.pot+.03,(.29,.36,.43,.32,.39)[t])
        if q<threshold and u>.1:return s.apply_action(Action('fold'))
        if (q>.8 or u<(.05,.09,.14,.11,.06)[t]) and 2 in menu(s):return s.apply_action(action_for_slot(s,2))
        return s.apply_action(Action('call'))
    return rival(s,i,j,(0,1,4,2,6)[t])

class Flop(Player):
    def __init__(self,name,table):
        super().__init__(name,rules)
        self.table062=table
    def begin(self):
        super().begin()
        self.edit062=None
    def act(self,s):
        m=super().act(s)
        if len(self.history060)<10 or sum(self.history060)<.7*len(self.history060):return m
        key,opts=decide(s,m)
        name=self.table062.get(key)
        if name in opts:
            self.edit062=key
            return opts[name]
        return m

def game062(s,a,i,t,step=0,rows=None):
    obs=None
    while not s.is_terminal():
        if s.current_player()==1:
            opponent(s,i,step,t)
            step+=1
            continue
        m=a.act(s)
        if rows is not None:
            key,opts=decide(s,m)
            if opts:
                scores={}
                for name,v in opts.items():
                    b=s.clone()
                    b.apply_action(v)
                    scores[name]=game062(b,copy.deepcopy(a),i,t,step)
                obs=[i,t,key,scores]
        s.apply_action(m)
    assert sum(s.returns())==0
    v=s.returns()[0]/spec.big_blind
    if obs:rows.append(obs+[v])
    return v

if __name__=='__main__':
    rows=[]
    j=int(os.environ['SHARD'])
    for t in (0,1,2):
        a=Player(f'train062-{j}-{t}',rules)
        for h in range(700):
            i=9200000+j*2100+700*t+h
            a.begin()
            v=game062(HoldemState.new(1702600000+i,spec),a,i,t,rows=rows)
            a.finish(v)
    Path('train062.json').write_text(json.dumps(rows))
