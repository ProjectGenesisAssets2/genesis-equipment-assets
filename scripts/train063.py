"""063: Learn response to a half-pot continuation bet after checking BB."""
from select062 import *
table062=json.loads(Path('research/dolly2-062/policy062.json').read_text())

def response063(s,a,m):
    if not a.active or not a.probe or not a.half or s.street!=1 or len(s.history)!=4 or s.current_player()!=0:return None,{}
    c=context(s)
    if not c.cost or 2*c.cost!=sum(c.paid)-c.cost or m.kind not in ('fold','call'):return None,{}
    q=strength(s,512)
    k=m.kind+'.'+str(bisect.bisect_right([.2,.3,.4,.5,.6,.7,.8],q))
    opts={'fold':Action('fold'),'call':Action('call')}
    opts.pop(m.kind)
    for label,num in [('min',1),('half',2),('pot',4)]:
        if c.low is None:continue
        to=c.low if num==1 else c.current+c.pot*num//4
        if c.low<=to<min(c.high,c.effective) and to-c.current<=c.pot:
            opts[label]=Action('raise_to',to-s._street_start[c.hero])
    return k,opts

class Respond(Selective):
    def __init__(self,name,table):
        super().__init__(name,table062)
        self.table063=table
    def begin(self):
        super().begin()
        self.edit063=None
    def act(self,s):
        m=super().act(s)
        k,opts=response063(s,self,m)
        name=self.table063.get(k)
        if name not in opts:return m
        self.edit063=k
        return opts[name]

def train(j):
    rows=[]
    for t in (0,1,2):
        a=Selective(f'train063-{j}-{t}',table062)
        for h in range(1200):
            i=10000000+j*3600+t*1200+h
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
                k,opts=response063(s,a,m)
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
    Path('train063.json').write_text(json.dumps(rows))

if __name__=='__main__':train(int(os.environ['SHARD']))
