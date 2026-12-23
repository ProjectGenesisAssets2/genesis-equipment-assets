"""064: Learn turn sizing after checking the BB flop."""
from select062 import *
table062=json.loads(Path('research/dolly2-062/policy062.json').read_text())

def response064(s,a,m):
    if not a.active or not a.probe or s.street!=2 or s.current_player()!=0:return None,{}
    if len(s.history)!=(5 if a.half else 4) or (s._street_start[0]!=(4 if a.half else 2)*s.spec.big_blind):return None,{}
    c=context(s)
    if c.cost or c.low is None or m.kind not in ('call','raise_to'):return None,{}
    q=strength(s,512)
    k=str(int(a.half))+'.'+m.kind+'.'+str(bisect.bisect_right([.3,.5,.7,.85],q))
    opts={}
    if m.kind=='raise_to':opts['pass']=Action('call')
    for name,num in [('quarter',1),('half',2),('pot',4),('value',6)]:
        if num==6 and q<.7:continue
        to=c.current+c.pot*num//4
        if c.low<=to<min(c.high,c.effective):
            act=Action('raise_to',to-s._street_start[c.hero])
            if act!=m:opts[name]=act
    return k,opts

class Respond(Selective):
    def __init__(self,name,table):
        super().__init__(name,table062)
        self.table064=table
    def begin(self):
        super().begin()
        self.edit064=None
    def act(self,s):
        m=super().act(s)
        k,opts=response064(s,self,m)
        name=self.table064.get(k)
        if name not in opts:return m
        self.edit064=k
        return opts[name]

def train(j):
    rows=[]
    for t in (0,1,2):
        a=Selective(f'train064-{j}-{t}',table062)
        for h in range(1200):
            i=10600000+j*3600+t*1200+h
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            step=0
            obs=None
            while not s.is_terminal():
                if s.current_player()==1:
                    opponent(s,i,step,t)
                    step+=1
                    continue
                m=a.act(s)
                k,opts=response064(s,a,m)
                if opts:
                    scores={}
                    for name,v in opts.items():
                        b=s.clone()
                        b.apply_action(v)
                        scores[name]=game062(b,copy.deepcopy(a),i,t,step)
                    if 'fold' in scores:assert scores['fold']==-2
                    obs=[i,t,k,scores]
                s.apply_action(m)
            assert sum(s.returns())==0
            v=s.returns()[0]/spec.big_blind
            if obs:rows.append(obs+[v])
            a.finish(v)
    Path('train064.json').write_text(json.dumps(rows))

if __name__=='__main__':train(int(os.environ['SHARD']))
